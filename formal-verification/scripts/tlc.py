"""Run one small trusted TLA+ model with the pinned TLC CLI. No downloads."""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import time

SHA256 = "660e7b331afbf57249801377f8352d12d953c838bf94e1dedd6b4c42bc6766c8"
NAME = r"[A-Za-z][A-Za-z0-9_]*"
FRAME = re.compile(r"^@!@!@STARTMSG (\d+):(\d+) @!@!@\n(.*?)^@!@!@ENDMSG \1 @!@!@$", re.M | re.S)
STATS = re.compile(r"([\d,]+) states generated, ([\d,]+) distinct states found, ([\d,]+) states left on queue\.")
# TLC 1.8.0 tlc2.output.EC message IDs paired with the process exit status.
VIOLATIONS = {11: ("deadlock", {2114}), 12: ("invariant", {2107, 2110}),
              13: ("temporal", {2108, 2112, 2116})}


def problem(reason, status="error"):
    return {"status": status, "reason": reason}


def coverage(messages, states, invariants, reach):
    # Only the last, final coverage block counts. Action counts are new:total.
    starts = [i for i, (code, _, _) in enumerate(messages) if code == 2201]
    if not starts:
        return problem("no final coverage report")
    actions, checked = set(), set()
    for i in range(starts[-1] + 1, len(messages)):
        code, _, body = messages[i]
        if code in (2202, 2777):
            break
        if code == 2772:
            hit = re.fullmatch(rf"<({NAME}) line .+>: [\d,]+:([\d,]+)", body)
            if hit and int(hit[2].replace(",", "")) > 0:
                actions.add(hit[1])
        if code == 2774 and i + 1 < len(messages):
            inv = re.fullmatch(rf"<({NAME}) line .+>", body)
            child, _, line = messages[i + 1]
            count = re.search(r": ([\d,]+)(?::[\d,]+)?$", line)
            if inv and child in (2221, 2775) and count and int(count[1].replace(",", "")) >= states:
                checked.add(inv[1])
    else:
        return problem("incomplete coverage report")
    missing = (set(invariants) - checked) | (set(reach) - actions)
    if missing:
        return problem("coverage missing for " + ", ".join(sorted(missing)), "unreached")
    return {"status": "complete"}


def classify(log, exit_code, invariants, properties, reach):
    """Require positive completion evidence, including any requested coverage."""
    messages = [(int(c), int(s), b.strip()) for c, s, b in FRAME.findall(log)]
    ids = [c for c, _, _ in messages]
    if set(ids) & {1001, 1002, 1003}:
        return problem("TLC ran out of memory", "limit")
    if (not ids or len(ids) != log.count("@!@!@STARTMSG") or len(ids) != log.count("@!@!@ENDMSG")
            or ids[-1] != 2186 or ids.count(2186) != 1):
        return problem("missing or malformed TLC output")
    if exit_code in VIOLATIONS:
        kind, markers = VIOLATIONS[exit_code]
        if any(c in markers and s == 1 for c, s, _ in messages):
            result = {"status": "violation", "kind": kind}
            # A stuttering self-loop can repeat the preceding action name in JSON.
            if kind == "temporal" and (2218 in ids or 2122 in ids):
                result["loop"] = "stuttering" if 2218 in ids else "back_to_state"
            return result
    if exit_code:
        return problem(f"TLC exit {exit_code}, inspect tlc.log")
    if 2149 in ids:
        return problem("TLC skipped a constant invariant", "unreached")
    # 2191 is the successful initial search when different paths reach a common start.
    ids = [2190 if c == 2191 else c for c in ids]
    required = [2262, 2187, 2220, 2219, 2185, 2189, 2190, 2193, 2199, 2194, 2186]
    if any(s for _, s, _ in messages) or any(ids.count(c) != 1 for c in required):
        return problem("missing or ambiguous completion evidence")
    if [c for c in ids if c in required] != required:
        return problem("unexpected message order")
    if 2201 not in ids[ids.index(2193):ids.index(2199)]:
        return problem("no final coverage after search")
    stats = STATS.fullmatch(messages[ids.index(2199)][2])
    if not stats:
        return problem("no final state counts")
    generated, states, left = (int(n.replace(",", "")) for n in stats.groups())
    if left or states > generated:
        return problem("incomplete search")
    if not states:
        return problem("empty initial state set", "unreached")
    if properties:
        temporal = r"Checking temporal properties for the complete state space with [1-9][\d,]* total distinct states"
        if not (ids.count(2212) == ids.count(2192) == ids.count(2267) == 1
                and ids.index(2190) < ids.index(2192) < ids.index(2267) < ids.index(2193)
                and re.match(temporal, messages[ids.index(2192)][2])):
            return problem("no complete temporal check for " + properties[0])
    result = coverage(messages, states, invariants, reach)
    return dict(result, states=states, generated=generated)


def config(args):
    names = args.invariant + args.property + args.reach
    if not (args.invariant or args.property) or len(args.property) > 1:
        raise ValueError("supply invariants and/or one temporal property")
    if len(names) != len(set(names)) or any(not re.fullmatch(NAME, n) for n in names):
        raise ValueError("use distinct simple operator names")
    if not math.isfinite(args.timeout) or args.timeout <= 0:
        raise ValueError("timeout must be positive and finite")
    lines, constants = ["SPECIFICATION Spec"], set()
    for setting in args.set:
        match = re.fullmatch(rf"({NAME})=(TRUE|FALSE|0|[1-9][0-9]*)", setting)
        if not match or match[1] in constants:
            raise ValueError("use one Name=TRUE, Name=FALSE or Name=natural per constant")
        constants.add(match[1])
        lines.append(f"CONSTANT {match[1]} = {match[2]}")
    lines.extend("INVARIANT " + n for n in args.invariant)
    lines.extend("PROPERTY " + n for n in args.property)
    return "\n".join(lines) + "\n"


def entry_module(args, directory):
    # TLC ignores unknown constant assignments in .cfg. Ask SANY to resolve
    # every name and TLC to check the effective value before exploring states.
    if not args.set:
        return args.model.name
    name = args.model.stem + "_Settings"
    lines = [f"---- MODULE {name} ----", "EXTENDS " + args.model.stem]
    lines.extend("ASSUME " + setting for setting in args.set)
    module = directory / (name + ".tla")
    module.write_bytes(("\n".join(lines) + "\n====\n").encode("ascii"))
    return module.name


def check(args, java, jar, scratch, entry):
    out = args.out
    log = out / "tlc.log"
    command = [java, "-Xmx256m", "-XX:+UseParallelGC", "-Dfile.encoding=UTF-8",
               "-Duser.language=en", "-Duser.country=US", "-jar", str(jar),
               "-workers", "1", "-fp", "0", "-lncheck", "final", "-tool", "-noGenerateSpecTE",
               "-coverage", "1", "-dumpTrace", "json", "trace.json", "-config", "Run.cfg", entry]
    env = os.environ.copy()
    for key in ("JAVA_TOOL_OPTIONS", "JDK_JAVA_OPTIONS", "_JAVA_OPTIONS", "CLASSPATH"):
        env.pop(key, None)
    with log.open("xb") as stream:
        try:
            run = subprocess.run(command, cwd=scratch, env=env, stdin=subprocess.DEVNULL,
                                 stdout=stream, stderr=subprocess.STDOUT, timeout=args.timeout)
        except subprocess.TimeoutExpired:
            return problem("TLC timed out", "limit")
    if log.stat().st_size > 4 * 1024 * 1024:
        return problem("TLC log exceeds 4 MiB review budget", "limit")
    result = classify(log.read_text(encoding="utf-8"), run.returncode,
                      args.invariant, args.property, args.reach)
    trace = scratch / "trace.json"
    if trace.is_file():
        shutil.copyfile(trace, out / trace.name)
        if result["status"] == "complete":
            return problem("unexpected counterexample")
    if result["status"] == "violation":
        if not trace.is_file() or not json.loads(trace.read_bytes()).get("counterexample", {}).get("state"):
            return problem("missing counterexample, inspect tlc.log")
    return dict(result, tlc_exit=run.returncode)


def run(args):
    cfg = config(args)
    if args.model.suffix != ".tla" or not re.fullmatch(NAME, args.model.stem):
        raise ValueError("use a simple ModuleName.tla")
    source = args.model.read_bytes()
    # Conservative source check, including comments. This is not a sandbox.
    unsafe = re.search(rb"\b(TLCSet|TLCGetAndSet|RandomElement|RandomSubset|RandomSetOfSubsets)\b", source)
    if unsafe:
        raise ValueError(f"{unsafe[0].decode()} can stop or sample an exhaustive search")
    if not args.jar:
        raise ValueError("provide --jar or TLA2TOOLS_JAR for TLC 1.8.0")
    binary = Path(args.jar).read_bytes()
    if hashlib.sha256(binary).hexdigest() != SHA256:
        raise ValueError("unexpected tla2tools.jar SHA-256, require v1.8.0")
    home = os.environ.get("JAVA_HOME")
    java = shutil.which(args.java or (str(Path(home) / "bin" / "java") if home else "java"))
    if not java:
        raise ValueError("provide --java or JAVA_HOME, or put Java on PATH")
    args.out.mkdir(parents=True, exist_ok=False)
    start = time.monotonic()
    with tempfile.TemporaryDirectory(prefix="tlc-") as folder:
        scratch = Path(folder)
        jar = scratch / "tla2tools.jar"
        jar.write_bytes(binary)
        (scratch / args.model.name).write_bytes(source)
        (scratch / "Run.cfg").write_bytes(cfg.encode("ascii"))
        entry = entry_module(args, scratch)
        for filename in {entry, args.model.name, "Run.cfg"}:
            shutil.copyfile(scratch / filename, args.out / filename)
        result = check(args, os.path.abspath(java), jar, scratch, entry)
    result.update(output=str(args.out.resolve()), module=entry, reach=args.reach, timeout=args.timeout,
                  seconds=round(time.monotonic() - start, 3), tlc="1.8.0", jar_sha256=SHA256)
    (args.out / "result.json").write_bytes((json.dumps(result) + "\n").encode("ascii"))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("model", type=Path)
    parser.add_argument("--out", type=Path, required=True, help="new evidence directory")
    parser.add_argument("--jar", default=os.environ.get("TLA2TOOLS_JAR"))
    parser.add_argument("--java", help="path to the Java executable")
    parser.add_argument("--timeout", type=float, default=30, help="seconds of TLC runtime")
    for flag in ("set", "invariant", "property", "reach"):
        parser.add_argument("--" + flag, action="append", default=[])
    try:
        result = run(parser.parse_args())
    except (OSError, ValueError, OverflowError) as exc:
        result = problem(str(exc))
    print(json.dumps(result))
    return {"complete": 0, "violation": 1}.get(result["status"], 2)


if __name__ == "__main__":
    sys.exit(main())
