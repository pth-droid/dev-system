"""Run from package root with python -B -m unittest validation.test_finite."""
from contextlib import closing
import itertools
import math
from pathlib import Path
import sqlite3
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "formal-verification" / "scripts"))
from finite import check, check_trace
from example import explore, moves, explain
sys.path.pop(0)


class Reachability(unittest.TestCase):
    def test_against_independent_transitive_closure(self):
        # Every directed graph on three nodes, including loops and disconnected nodes.
        for bits in range(512):
            edges = {(a, b) for a, b in itertools.product(range(3), repeat=2)
                     if bits & (1 << (3*a + b))}
            reachable = {0}
            for _ in range(2):
                reachable |= {b for a, b in edges if a in reachable}
            for bad in range(3):
                r = check([0], lambda x: (b for a, b in edges if a == x),
                          lambda x: x != bad, max_states=3, max_edges=9)
                if bad in reachable:
                    self.assertEqual(r.status, "violation")
                    self.assertEqual((r.path[0], r.path[-1]), (0, bad))
                    self.assertTrue(all(pair in edges for pair in zip(r.path, r.path[1:])))
                    self.assertEqual(len(r.path), 1 if not bad else 2 if (0, bad) in edges else 3)
                else:
                    self.assertEqual(r.status, "complete")
                    self.assertEqual(r.states, len(reachable))
                    self.assertEqual(r.edges, sum(a in reachable for a, b in edges))

    def test_shortest_of_unequal_paths(self):
        graph = {0: [1, 2], 1: [4], 2: [3], 3: [4], 4: []}
        r = check([0], graph.get, lambda n: n != 4)
        self.assertEqual(r.path, (0, 1, 4))

    def test_multiple_starts_and_witness(self):
        r = check([0, 3], lambda n: [n+1] if n < 4 else [], lambda n: n < 4)
        self.assertEqual(r.path, (3, 4))
        self.assertEqual(check([0], lambda n: [], lambda n: True,
                               witness=lambda n: n > 0).status, "unreached")

    def test_limits_never_pass(self):
        self.assertEqual(check([0, 1], lambda n: [], lambda n: True,
                               max_states=1).status, "limit")
        for limits in [dict(max_states=2), dict(max_edges=1)]:
            r = check([0], lambda n: [n+1], lambda n: True, **limits)
            self.assertEqual(r.status, "limit")

        def repeats(n):
            yield from itertools.repeat(n, 4)
            self.fail("search continued after exhausting its edge budget")

        r = check([0], repeats, lambda n: True, max_edges=3)
        self.assertEqual(r.status, "limit")

    def test_limits_count_distinct_starts(self):
        r = check([0, 0], lambda n: [n], lambda n: True, max_states=1, max_edges=1)
        self.assertEqual((r.status, r.states, r.edges), ("complete", 1, 1))

    def test_check_initial_states_before_expansion(self):
        r = check([0, 1], lambda n: [2], lambda n: n != 1, max_states=2)
        self.assertEqual((r.status, r.path), ("violation", (1,)))

    def test_predicates_run_before_merging_equal_values(self):
        # Python considers these two representations equal.
        def positive_sign(n):
            return math.copysign(1, n) > 0

        for starts in ([0.0, -0.0], [0.0]):
            r = check(starts, lambda n: [-0.0], positive_sign)
            self.assertEqual(r.status, "violation")
            self.assertFalse(positive_sign(r.path[-1]))
            self.assertEqual(len(r.path), 3 - len(starts))

    def test_require_explicit_status(self):
        for r in (check([0], lambda n: [], lambda n: False),
                  check([0], lambda n: [], lambda n: True),
                  check([0], lambda n: [1], lambda n: True, max_states=1),
                  check([0], lambda n: [], lambda n: True, witness=lambda n: False)):
            with self.assertRaises(TypeError):
                bool(r)

    def test_require_a_list_of_initial_states(self):
        # A pair of phases is one state. Iterating its strings hid double booking.
        start = ("idle", "idle")
        for bad in (start, (start,), "idle", {start}, iter([start]), None):
            with self.subTest(starts=bad), self.assertRaises(ValueError):
                check(bad, lambda s: moves(s, False), lambda s: s.count("held") <= 1)
        self.assertEqual(explore(False).status, "violation")

    def test_zero_limits_are_invalid(self):
        for limit in ("max_states", "max_edges"):
            with self.subTest(limit=limit), self.assertRaises(ValueError):
                check([0], lambda n: [], lambda n: True, **{limit: 0})

    def test_limits_must_be_integers(self):
        for limit in ("max_states", "max_edges"):
            for value in (True, False, 1.0):
                with self.subTest(limit=limit, value=value), self.assertRaises(ValueError):
                    check([0], lambda n: [], lambda n: True, **{limit: value})

    def test_one_edge_beyond_limit_including_repeats(self):
        for count, status in [(2, "complete"), (3, "limit")]:
            r = check([0], lambda n: [n] * count, lambda n: True, max_edges=2)
            self.assertEqual((r.status, r.edges, r.states), (status, 2, 1))

    def test_witness_on_equal_arrival(self):
        # Same hash key, but the negative sign is only seen on the second arrival.
        r = check([0.0], lambda n: [-0.0], lambda n: True,
                  witness=lambda n: math.copysign(1, n) < 0)
        self.assertEqual((r.status, r.states, r.edges), ("complete", 1, 1))

    def test_violation_on_first_state_beyond_storage_limit(self):
        for starts, path, edges in [([0, 1], (1,), 0), ([0], (0, 1), 1)]:
            r = check(starts, lambda n: [1], lambda n: n == 0, max_states=1)
            self.assertEqual((r.status, r.path, r.states, r.edges),
                             ("violation", path, 1, edges))
        r = check([0], lambda n: [1], lambda n: True, max_states=1)
        self.assertEqual((r.status, r.states, r.edges), ("limit", 1, 1))

    def test_bad_models(self):
        with self.assertRaises(ValueError):
            check([], lambda n: [], lambda n: True)
        with self.assertRaises(TypeError):
            check([1], lambda n: [], lambda n: "False")
        with self.assertRaises(ZeroDivisionError):
            check([1], lambda n: [1/0], lambda n: True)


class Trace(unittest.TestCase):
    def test_trace_requires_at_least_one_transition(self):
        for observed in ([], [0], "01", (0, 1)):
            with self.subTest(observed=observed), self.assertRaises(ValueError):
                check_trace([0], lambda n: [1], observed)
        with self.assertRaises(ValueError):
            check_trace(("a", "b"), lambda n: [1], ["a", 1])
        with self.assertRaises(ValueError):
            check_trace([0], lambda n: [1], [0, 1], max_edges=True)

    def test_stop_at_first_mismatch(self):
        def next_step(n):
            if n > 1:
                self.fail("looked past a mismatch")
            return [n + 1]

        self.assertEqual(check_trace([0], next_step, [2, 3]), ("mismatch", 0))
        self.assertEqual(check_trace([0, 3], next_step, [0, 1, 3, 4]), ("mismatch", 2))
        # An unchanged read is allowed only if the model permits it.
        self.assertEqual(check_trace([0], next_step, [0, 0]), ("mismatch", 1))

    def test_observation_types_are_part_of_the_rule(self):
        policy = {0: [1], 1: [1]}
        for observed, index in [([False, True], 0), ([0, True], 1), ([0, 1, 1.0], 2)]:
            self.assertEqual(check_trace([0], policy.get, observed), ("mismatch", index))
        r = check_trace([(0,)], lambda n: [(1,)], [(0,), (True,)])
        self.assertEqual(r, ("mismatch", 1))
        r = check_trace([False], lambda n: [True], [False, True])
        self.assertEqual(r, ("matched", 1))

    def test_edge_budget_is_shared_across_steps(self):
        graph = {0: [2, 1], 1: [1]}
        for budget, expected in [(2, "limit"), (3, "matched")]:
            r = check_trace([5, 0], graph.get, [0, 1, 1], max_edges=budget)
            self.assertEqual((r.status, r.index), (expected, 2))
            with self.assertRaises(TypeError):
                bool(r)

        def repeats(n):
            yield from itertools.repeat(n, 4)
            self.fail("trace search continued after exhausting its edge budget")

        r = check_trace([0], repeats, [0, 1], max_edges=3)
        self.assertEqual(r.status, "limit")

    def test_dead_end_and_broken_generator(self):
        self.assertEqual(check_trace([0], lambda n: [], [0, 1]), ("mismatch", 1))
        with self.assertRaises(ZeroDivisionError):
            check_trace([0], lambda n: [1/0], [0, 1])


class Reservation(unittest.TestCase):
    def test_reject_malformed_seat_states(self):
        for wrong in (["idle", "idle"], [("idle",)], [("idle", "typo")]):
            with self.subTest(starts=wrong), self.assertRaises(ValueError):
                check(wrong, lambda s: moves(s, False), lambda s: s.count("held") <= 1)

    def test_explanation_follows_the_actual_order(self):
        path = explore(False).path
        for order in (path, tuple(s[::-1] for s in path)):
            actors = ["AB"[next(i for i in range(2) if a[i] != b[i])]
                      for a, b in zip(order, order[1:])]
            lines = explain(order).splitlines()
            self.assertEqual([line.split()[0] for line in lines], actors)
            diagram = explain(order, mermaid=True)
            self.assertEqual(diagram.count("-->"), len(actors))
            for line in lines:
                self.assertIn(line, diagram)

    def test_replay_on_storage(self):
        trace = explore(False).path

        def replay(guarded):
            with tempfile.TemporaryDirectory() as tmp:
                db = Path(tmp) / "demo.db"
                with (closing(sqlite3.connect(db, isolation_level=None)) as a,
                      closing(sqlite3.connect(db, isolation_level=None)) as b):
                    a.execute("CREATE TABLE seats(held INTEGER)")
                    a.execute("INSERT INTO seats VALUES (0)")
                    write = "UPDATE seats SET held = held + 1"
                    if guarded:
                        write += " WHERE held < 1"
                    observed = [a.execute("SELECT held FROM seats").fetchone()[0]]
                    accepted = 0
                    for old, new in zip(trace, trace[1:]):
                        i, = [j for j in range(2) if old[j] != new[j]]
                        worker = (a, b)[i]
                        if new[i] == "checked":
                            self.assertEqual(worker.execute("SELECT held FROM seats").fetchone(), (0,))
                        else:
                            self.assertEqual(new[i], "held")
                            accepted += worker.execute(write).rowcount
                            observer = b if worker is a else a
                            observed.append(observer.execute("SELECT held FROM seats").fetchone()[0])
                with closing(sqlite3.connect(db)) as reader:
                    return accepted, reader.execute("SELECT held FROM seats").fetchone()[0], observed

        # Compare actual post-write counts with a one-seat policy, independently
        # of the model that supplied the order of reads and writes.
        policy = {0: [1], 1: [1]}
        for guarded, count, outcome in [(False, 2, "mismatch"), (True, 1, "matched")]:
            accepted, stored, observed = replay(guarded)
            self.assertEqual((accepted, stored), (count, count))
            self.assertEqual(check_trace([0], policy.get, observed), (outcome, 2))

    def test_schedules(self):
        # Independent oracle using two reads and two writes in every legal order.
        def holders(schedule):
            available = True
            observed = {}
            count = 0
            for worker in schedule:
                if worker not in observed:
                    observed[worker] = available
                elif observed[worker]:
                    count += 1
                    available = False
            return count

        self.assertEqual(holders("AABB"), 1)
        self.assertEqual(holders("ABAB"), 2)
        schedules = set(itertools.permutations("AABB"))
        self.assertEqual(sum(holders(s) > 1 for s in schedules), 4)
        split = explore(False)
        self.assertEqual(split.status, "violation")
        self.assertEqual(len(split.path), 5)
        self.assertEqual(split.path[-1], ("held", "held"))
        atomic = explore(True)
        self.assertEqual((atomic.status, atomic.states, atomic.edges), ("complete", 3, 2))
