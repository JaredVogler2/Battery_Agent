"""Test the entire finite-budget calculation, offline, with exact inputs."""
import csv
from fractions import Fraction as R
from io import StringIO
from itertools import product
import os
from random import Random
import unittest

from figure import chart
from classical import diameter, results as historical
from clock_planner import plan
from endpoint import limits, observe
from inverse import Incompatible
from retime import Band, Meter, Trial, best_trial, width_at
from sequence import Sequence
from sequence_trials import future_cost, results as blind_results
from timed_trials import cost, results as stamped_results
from solve import HERE, TARGET


class Tests(unittest.TestCase):
    def test_all_tables(self):
        files = {**blind_results(), **stamped_results(), "classical.csv": historical(), "clock.svg": chart()}
        for name, body in files.items():
            self.assertEqual((HERE / name).read_text(), body, name)

    def test_prior_equivalence(self):
        for L, rate, w, e in product((1, 65, 74), (75, 150), (R(1, 8), 1, 10, 100), (0, R(1, 4), 2)):
            band = Band(L, 100, (), ((TARGET, w),))
            m = Meter.fixed(rate, 0, e)
            self.assertEqual(diameter(w, 1, R(rate, rate - L), e),
                             width_at(band, TARGET, best_trial(band, TARGET, m)))

    def test_independent_two_stage(self):
        with (HERE / "check" / "horizon.csv").open() as f:
            for row in csv.DictReader(f):
                m = Meter(147, 153, row["drift_h"], row["error_pp"])
                seq = Sequence(65, 100, m)
                band = Band(65)
                n = 1 if row["policy"] == "greedy_first" else 2
                trial = seq.trial(band, TARGET, n)
                self.assertEqual(trial.start, R(row["first_h"]))
                self.assertEqual(future_cost(seq, band, TARGET, trial, 1)[0],
                                 R(row["two_report_width_pp"]))

    def test_adversarial_reports(self):
        # Reproducible extended sweep with F20_EXTENSIVE=1.
        k = Random(7167).randint
        count = 2200 if os.getenv("F20_EXTENSIVE") == "1" else 80
        for _ in range(count):
            L, Q = k(1, 8), k(1, 10)
            s = L + k(1, 8)
            r = k(s, s + 10)
            e = R(k(0, 5), 8)
            d = e / r + R(k(0, 5), 20)
            t = 2 * d + R(Q, s) + k(0, 2)
            a = k(0, Q)
            b = k(a, Q)
            trial = Trial(d + R(k(0, 30), 10), Meter(s, r, d, e))
            band = Band(L, Q, ((t, a),), ((t, b),))
            timed = Sequence(L, Q, trial.meter, True)
            blind = Sequence(L, Q, trial.meter)
            for n in range(1, 6):
                for game in (timed, blind):
                    v = game.value(a, b, n)
                    pick = game.trial(band, t, n)
                    check = cost if game.stamped else future_cost
                    self.assertEqual(check(game, band, t, pick, n - 1)[0], v)
                    self.assertGreaterEqual(check(game, band, t, trial, n - 1)[0], v, (game, a, b, n, t, pick, trial))
                    self.assertLessEqual(v, game.value(a, b, n - 1))
                self.assertLessEqual(timed.value(a, b, n), blind.value(a, b, n))

    def test_end_update(self):
        trial = Trial(1, Meter(147, 153, "1/60", "0.25"))
        band = Band(65).exact("1.1", 15)
        updated = observe(band, trial, 15, "1.1")
        self.assertEqual(updated.limits("1.1").width, 0)
        with self.assertRaises(Incompatible):
            observe(band, trial, 15, "1.6", "0.02")
        with self.assertRaises(Incompatible):
            observe(band, trial, 18, "1.1")
        with self.assertRaises(ValueError):
            observe(band, trial, 15, "1.1", "-0.1")
        # A log with an exact known current and clock can infer charge
        # from time alone. The observation update handles this corner.
        m = Meter.fixed(150, 0, 5)
        self.assertEqual(observe(Band(65), Trial(1, m), 14, "1.1").limits("1.1").width, 0)
        with self.assertRaises(ValueError):
            Sequence(65, 100, m, True)
        with self.assertRaises(ValueError):
            Sequence(65, 100, m).trial(band, "0.1", 1)
        with self.assertRaises(ValueError):
            Sequence(65, 100, m).value(5, 7, -1)

    def test_end_cost(self):
        band = Band(65)
        m = Meter(147, 153, "1/60", "1/4")
        prev = R(0)
        for sec in range(0, 181, 3):
            lo, hi, tr = limits(band, TARGET, m, R(sec, 3600), 4)
            self.assertEqual(lo, hi)
            self.assertGreaterEqual(lo, prev)
            prev = lo
            if sec < 65:
                self.assertEqual(lo, R(66981, 23618))
            elif sec >= 101:
                self.assertEqual(lo, R(62799, 15254))
            else:
                self.assertEqual(lo, R(1, 2) + R(130 * sec, 3600))

    def test_cli(self):
        def run(s, stamp):
            return plan(StringIO(s), speed=65, cap=100, target=TARGET, slow=147, fast=153,
                        drift="1/60", error="1/4", stamp=stamp, remaining=4)

        header = "nominal_h,observed_pp,observed_end_h\n"
        a = run(header, "1/60")
        self.assertEqual(a["next_nominal_start_h"], R(245297, 354270))
        self.assertEqual(a["best_worst_width_bounds_pp"], [R(66981, 23618)] * 2)
        b = run("nominal_h,observed_pp\n", None)
        self.assertEqual(b["best_worst_width_bounds_pp"], [R(62799, 15254)] * 2)
        with self.assertRaises(ValueError):
            run(header + "1,100,1.1\n", "1/60")
        with self.assertRaises(ValueError):
            run(header, None)

    def test_replay_curves(self):
        for timed in (True, False):
            prefix = "timed_" if timed else ""
            with (HERE / (prefix + "worlds.csv")).open() as f:
                rows = list(csv.DictReader(f))
            groups = {}
            for row in rows:
                k = tuple(row[key] for key in (("drift_h", "error_pp", "budget", "curve")
                          if timed else ("slow", "fast", "drift_h", "error_pp", "budget", "curve")))
                groups.setdefault(k, []).append(row)
            self.assertEqual(len(groups), 24 if timed else 96)
            for group in groups.values():
                row = group[0]
                band = Band(65)
                m = Meter(row.get("slow", 147), row.get("fast", 153), row["drift_h"], row["error_pp"])
                for v in group:
                    tr = Trial(v["start_h"], m)
                    if timed:
                        band = observe(band, tr, v["report_pp"], v["end_h"])
                    else:
                        band = band.observe(tr, v["report_pp"])
                fixed = band.exact(TARGET, row["target_pp"])
                for v in group:
                    h = R(v["actual_start_h"] if timed else v["actual_h"])
                    r = R(v["actual_rate"])
                    q = R(v["actual_charge"] if timed else v["actual_q"])
                    self.assertTrue(m.slow <= r <= m.fast)
                    self.assertLessEqual(abs(h - R(v["start_h"])), m.drift)
                    self.assertLessEqual(abs(q - R(v["report_pp"])), m.error)
                    self.assertEqual(fixed.limits(h + q / r).low, q)
                    if timed:
                        self.assertEqual(h + q / r, R(v["end_h"]))


if __name__ == "__main__":
    unittest.main()
