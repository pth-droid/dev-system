"""Run with python -B -m unittest validation.test_tlc. Set TLA2TOOLS_JAR for live tests."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "formal-verification"
SCRIPT = SKILL / "scripts" / "tlc.py"
ORDER = SKILL / "assets" / "OrderSync.tla"
SEAT = ROOT / "validation" / "Seat.tla"
sys.path.insert(0, str(SCRIPT.parent))
import tlc
sys.path.pop(0)


def frame(code, body="", severity=0):
    return f"@!@!@STARTMSG {code}:{severity} @!@!@\n{body}\n@!@!@ENDMSG {code} @!@!@\n"


class Evidence(unittest.TestCase):
    def setUp(self):
        self.log = "".join([
            frame(2262), frame(2187), frame(2220), frame(2219), frame(2185),
            frame(2212), frame(2189), frame(2190),
            frame(2192, "Checking temporal properties for the complete state space with 3 total distinct states"),
            frame(2267), frame(2193), frame(2201),
            frame(2772, "<Retry line 1, col 1 of module Example>: 0:1"),
            frame(2774, "<Safe line 1, col 1 of module Example>"),
            frame(2221, "  line 2 of module Example: 3"), frame(2202),
            frame(2199, "5 states generated, 3 distinct states found, 0 states left on queue."),
            frame(2194), frame(2186)])

    def result(self, log, code=0):
        return tlc.classify(log, code, ["Safe"], ["EventuallyDone"], ["Retry"])["status"]

    def test_complete_needs_all_evidence(self):
        self.assertEqual(self.result(self.log), "complete")
        for code in (2187, 2219, 2185, 2190, 2192, 2267, 2193, 2772, 2774, 2221, 2199, 2194, 2186):
            lines = self.log.splitlines(keepends=True)
            i = next(i for i, line in enumerate(lines) if f"STARTMSG {code}:" in line)
            with self.subTest(code=code):
                self.assertNotEqual(self.result("".join(lines[:i] + lines[i+3:])), "complete")

    def test_common_initial_state_and_progress_evidence(self):
        self.assertEqual(self.result(self.log.replace(frame(2190), frame(2191))), "complete")
        for log in (self.log.replace(frame(2212), ""),
                    self.log.replace("3 total distinct", "0 total distinct")):
            self.assertEqual(self.result(log), "error")

    def test_reject_unsafe_successes(self):
        for bad in (self.log[:-8], self.log * 2, self.log.replace("0 states left", "1 states left"),
                    self.log.replace("3 distinct states found", "0 distinct states found"),
                    self.log.replace("complete state space", "current state space"),
                    self.log.replace("<Safe line", "<Other line"),
                    self.log.replace("Example: 3", "Example: 0"),
                    frame(2111, "failure", 1) + self.log,
                    self.log.replace(frame(2193), frame(2149, "constant", 3) + frame(2193))):
            self.assertNotEqual(self.result(bad), "complete")
        self.assertEqual(self.result(self.log.replace("0:1", "0:0")), "unreached")
        for code in (1, 11, 12, 13, 14):
            self.assertEqual(self.result(self.log, code), "error")


class Execution(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="TLC test ")
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def invoke(self, model, *args, expected="complete", kind=None, out="evidence"):
        run = subprocess.run([sys.executable, "-B", str(SCRIPT), str(model),
                              "--out", out, *args], cwd=self.root, capture_output=True,
                             text=True, encoding="utf-8", timeout=30)
        self.assertEqual(run.returncode, {"complete": 0, "violation": 1}.get(expected, 2),
                         (run.stdout, run.stderr))
        result = json.loads(run.stdout)
        self.assertEqual(result["status"], expected, result)
        if kind:
            self.assertEqual(result["kind"], kind)
        return result

    def test_invalid_config_rejected_before_execution(self):
        for args in [[], ["--invariant", "Ok\nCHECK_DEADLOCK FALSE"],
                     ["--property", "A", "--property", "B"],
                     ["--invariant", "Safe", "--set", "X=TRUE\nCONSTRAINT Filter"],
                     ["--invariant", "Safe", "--set", "X=1", "--set", "X=2"]]:
            with self.subTest(args=args):
                self.invoke(ORDER, *args, expected="error")
                self.assertFalse((self.root / "evidence").exists())

    def test_sampling_or_stopping_cannot_support_exhaustive_results(self):
        path = self.root / ORDER.name
        for name in ("RandomElement", "RandomSubset", "RandomSetOfSubsets", "TLCSet", "TLCGetAndSet"):
            with self.subTest(name=name):
                path.write_text(ORDER.read_text().replace("copies = 0", f"copies = {name}({{0}})"))
                result = self.invoke(path, "--invariant", "Safe", expected="error")
                self.assertIn(name, result["reason"])
                self.assertFalse((self.root / "evidence").exists())

    def test_wrong_jar_never_runs(self):
        jar = self.root / "fake.jar"
        jar.write_bytes(b"not TLC")
        result = self.invoke(ORDER, "--invariant", "Safe", "--jar", str(jar), expected="error")
        self.assertIn("SHA-256", result["reason"])

    def test_existing_output_is_preserved(self):
        folder = self.root / "evidence"
        folder.mkdir()
        marker = folder / "result.json"
        marker.write_text("keep")
        self.invoke(ORDER, "--invariant", "Safe", expected="error")
        self.assertEqual(marker.read_text(), "keep")


@unittest.skipUnless(os.environ.get("TLA2TOOLS_JAR"), "Optional TLC runtime not configured")
class LiveTLC(unittest.TestCase):
    setUp = Execution.setUp
    invoke = Execution.invoke

    def order(self, dedupe, acknowledge, *extra, **kwargs):
        return self.invoke(ORDER, "--set", f"Dedupe={dedupe}", "--set", f"AckExisting={acknowledge}",
                           "--invariant", "Safe", "--reach", "LoseReply", *extra, **kwargs)

    def trace(self):
        path = self.root / "evidence" / "trace.json"
        return json.loads(path.read_text(encoding="utf-8"))["counterexample"]

    def test_control_and_storage(self):
        result = self.order("TRUE", "TRUE", "--property", "EventuallyDone", "--reach", "Retry")
        self.assertEqual(result["states"], 3)
        out = self.root / "evidence"
        self.assertEqual(json.loads((out / "result.json").read_text(encoding="utf-8")), result)
        self.assertTrue((out / "tlc.log").is_file())
        self.assertEqual((out / ORDER.name).read_bytes(), ORDER.read_bytes())
        self.assertFalse((out / "trace.json").exists())

    def test_duplicate_write(self):
        self.order("FALSE", "FALSE", "--property", "EventuallyDone", expected="violation", kind="invariant")
        self.assertEqual(self.trace()["state"][-1][1]["copies"], 2)

    def test_safety_can_pass_despite_infinite_retry(self):
        self.order("TRUE", "FALSE", out="safety")
        result = self.order("TRUE", "FALSE", "--property", "EventuallyDone", expected="violation", kind="temporal")
        self.assertEqual(result["loop"], "back_to_state")
        self.assertEqual([a[1]["name"] for a in self.trace()["action"]], ["LoseReply", "Retry", "Wake"])
        self.assertEqual(self.trace()["action"][-1][-1][0], 2)

    def test_unreachable_action(self):
        self.order("TRUE", "TRUE", "--reach", "Wake", expected="unreached")

    def test_seat_matches_python(self):
        fixed = self.invoke(SEAT, "--set", "Atomic=TRUE", "--invariant", "AtMostOne", out="fixed")
        self.assertEqual(fixed["states"], 3)
        self.invoke(SEAT, "--set", "Atomic=FALSE", "--invariant", "AtMostOne", expected="violation")
        self.assertEqual(len(self.trace()["action"]), 4)

    def test_deadlock_is_not_success(self):
        path = self.root / ORDER.name
        path.write_text(ORDER.read_text().replace(r" \/ Done", ""), encoding="utf-8")
        self.invoke(path, "--set", "Dedupe=TRUE", "--set", "AckExisting=TRUE",
                    "--invariant", "Safe", expected="violation", kind="deadlock")

    def test_empty_start_and_inactive_rule(self):
        for index, (before, after) in enumerate([
                ('phase = "new" /\\ copies = 0', 'phase = "new" /\\ copies = 0 /\\ FALSE'),
                ('Safe == copies <= 1 /\\ (phase = "done" => copies = 1)', 'Safe == TRUE')]):
            path = self.root / ORDER.name
            raw = ORDER.read_text().replace(before, after)
            self.assertNotEqual(raw, ORDER.read_text())
            path.write_text(raw, encoding="utf-8")
            self.invoke(path, "--set", "Dedupe=TRUE", "--set", "AckExisting=TRUE",
                        "--invariant", "Safe", expected="unreached", out=f"bad{index}")

    def test_unfair_scheduler_can_stutter(self):
        path = self.root / ORDER.name
        path.write_text(ORDER.read_text().replace(r" /\ WF_vars(Next)", ""), encoding="utf-8")
        result = self.invoke(path, "--set", "Dedupe=TRUE", "--set", "AckExisting=TRUE",
                             "--property", "EventuallyDone", expected="violation", kind="temporal")
        self.assertEqual(result["loop"], "stuttering")
        self.assertIn("Stuttering", (self.root / "evidence" / "tlc.log").read_text(encoding="utf-8"))

    def test_unknown_setting_cannot_be_silently_ignored(self):
        self.order("TRUE", "TRUE", "--property", "EventuallyDone",
                   "--set", "RetiredOption=FALSE", expected="error")

    def test_constant_property_is_inconclusive(self):
        path = self.root / ORDER.name
        path.write_text(ORDER.read_text().replace('<>(phase = "done")', 'TRUE'), encoding="utf-8")
        self.invoke(path, "--set", "Dedupe=TRUE", "--set", "AckExisting=TRUE",
                    "--property", "EventuallyDone", expected="error")

    def test_malformed_and_timeout(self):
        self.order("TRUE", "TRUE", "--property", "UnknownName", expected="error")
        self.order("TRUE", "TRUE", "--timeout", "0.001", expected="limit", out="timeout")
