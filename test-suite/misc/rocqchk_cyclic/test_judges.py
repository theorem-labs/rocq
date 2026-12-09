#!/usr/bin/env python3
"""Unit tests of C6-linear's arithmetic and run.judge_all's DIFF aggregation.

The C6 tests cover each boundary case of judges.c6_bytes_rule and judges.c6_growth_rule, and the order of
c6_growth_rule's checks, which decides the reason when two of them fail.
judges.c6_linear, which reads the runs,
checks each run's bytes with c6_bytes_rule as soon as it has read the run, so before any check of c6_growth_rule.
It is pure: it starts no process and reads no file. misc/rocqchk_cyclic.sh runs it before run.py, and fails when it
fails:

  python3 -B misc/rocqchk_cyclic/test_judges.py     (from test-suite/)
  python3 -B -m unittest test_judges                (from test-suite/misc/rocqchk_cyclic/)

The DIFF tests distinguish selected native success, native failure, not run, and unselected stale reasons.
The reasons below are the judge's texts, written out again rather than taken from judges.py or run.py."""
import os
import sys
import unittest

sys.dont_write_bytecode = True  # no __pycache__ in the source tree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from judges import c6_bytes_rule, c6_growth_rule, c6_linear  # noqa: E402
from run import judge_all  # noqa: E402

RUNS = (("N", 2000), ("2N", 4000), ("4N", 8000))  # (label, n) of each run; the rules take the runs as an argument
LABELS = [label for label, _ in RUNS]  # N, 2N, 4N
LIBS = ["T.C6_%d" % n for _, n in RUNS]
KEYS = ("objects", "edges", "lookups")

# Counters that pass every check: each counter grows 2 times at each step, lookups stay below edges, and each run's
# bytes equal its library value's length.
LENGTHS = (61234, 122468, 244936)
BASE = {"objects": (400, 800, 1600), "edges": (4000, 8000, 16000), "lookups": (40, 80, 160)}
# The value of a counter at the run a step starts from: N for step 0 (N to 2N), 2N for step 1 (2N to 4N).
FROM = (400, 800)


def counts(**over):
    """The counters of the three runs: BASE and bytes = LENGTHS, each counter named in `over` set to its three
    values."""
    vals = dict(BASE, bytes=LENGTHS)
    vals.update(over)
    return [{k: vals[k][i] for k in ("bytes",) + KEYS} for i in range(3)]


def grown(step, b):
    """The three values of a counter that goes from FROM[step] to b at `step` and grows 2 times at the other step."""
    return (FROM[0], b, 2 * b) if step == 0 else (FROM[0], FROM[1], b)


def growth_rule(**over):
    """c6_growth_rule on the counters counts(**over)."""
    return c6_growth_rule(RUNS, counts(**over))


def t_growth(k, step):
    return "%s grows by more than 2.25 times from %s to %s" % (k, LABELS[step], LABELS[step + 1])


def t_bytes(i):
    return "bytes is not the library value's length for %s" % LIBS[i]


def t_lookups(i):
    return "lookups exceed edges at %s" % LABELS[i]


class C6LinearRule(unittest.TestCase):

    # each of objects, edges and lookups, at each step, at the ratio num / den, plus `extra`
    def growth(self, num, den, extra, fails):
        for k in KEYS:
            for step in (0, 1):
                with self.subTest(counter=k, step="%s to %s" % (LABELS[step], LABELS[step + 1])):
                    self.assertEqual(FROM[step] * num % den, 0)
                    b = FROM[step] * num // den + extra
                    self.assertEqual(growth_rule(**{k: grown(step, b)}), t_growth(k, step) if fails else None)

    def test_growth_2_24_ok(self):
        self.growth(56, 25, 0, False)

    def test_growth_2_25_ok(self):
        self.growth(9, 4, 0, False)

    def test_growth_just_above_2_25_fails(self):
        self.growth(9, 4, 1, True)

    def test_growth_2_26_fails(self):
        self.growth(113, 50, 0, True)

    def test_lookups_equal_edges_ok(self):
        self.assertIsNone(growth_rule(lookups=BASE["edges"]))

    def test_lookups_edges_plus_one_fails(self):
        for i in range(3):
            with self.subTest(run=LABELS[i]):
                lookups = list(BASE["edges"])
                lookups[i] += 1
                self.assertEqual(growth_rule(lookups=lookups), t_lookups(i))

    def test_bytes_equal_length_ok(self):
        for i, c in enumerate(counts()):
            with self.subTest(run=LABELS[i]):
                self.assertIsNone(c6_bytes_rule(LIBS[i], c, LENGTHS[i]))

    def bytes_off(self, d):
        for i, c in enumerate(counts(bytes=[n + d for n in LENGTHS])):
            with self.subTest(run=LABELS[i]):
                self.assertEqual(c6_bytes_rule(LIBS[i], c, LENGTHS[i]), t_bytes(i))

    def test_bytes_length_plus_one_fails(self):
        self.bytes_off(1)

    def test_bytes_length_minus_one_fails(self):
        self.bytes_off(-1)

    # The order of c6_growth_rule's checks: growth, objects then edges then lookups, each N to 2N then 2N to 4N;
    # lookups <= edges, in run order.

    def test_order_growth_counter_before_step(self):
        self.assertEqual(growth_rule(objects=grown(1, 1801), edges=(4000, 9001, 18002)), t_growth("objects", 1))
        self.assertEqual(growth_rule(edges=(4000, 8000, 18001), lookups=grown(0, 901)), t_growth("edges", 1))

    def test_order_growth_steps_in_order(self):
        self.assertEqual(growth_rule(objects=(400, 1000, 2500)), t_growth("objects", 0))

    def test_order_growth_before_lookups(self):
        self.assertEqual(growth_rule(objects=grown(0, 901), lookups=(4001, 8000, 16000)), t_growth("objects", 0))

    def test_order_lookups_in_run_order(self):
        self.assertEqual(growth_rule(lookups=(4000, 8001, 16001)), t_lookups(1))

    def test_c6_linear_not_run(self):
        self.assertEqual(c6_linear({}, RUNS), "not run")


class DiffAggregateRule(unittest.TestCase):

    def test_selected_native_success(self):
        self.assertEqual(judge_all([], {}, {}, None, run_diff=True), {"DIFF-corpus": None})

    def test_selected_native_failure(self):
        reason = "the differential program did not complete"
        self.assertEqual(judge_all([], {}, {}, reason, run_diff=True), {"DIFF-corpus": reason})

    def test_selected_not_run(self):
        self.assertEqual(judge_all([], {}, {}, "not run", run_diff=True), {"DIFF-corpus": "not run"})

    def test_unselected_ignores_stale_reason(self):
        self.assertEqual(judge_all([], {}, {}, "the differential program did not complete", run_diff=False), {})


if __name__ == "__main__":
    unittest.main()
