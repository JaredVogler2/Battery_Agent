"""F19 extension. Bounds, integration, falsifiers and optional two-workbook verification."""
import os
from math import isclose
from pathlib import Path
from random import Random
import unittest
from xml.etree import ElementTree as ET

import chart
import extension as e
import voltage_profile as v


class ElectricalTests(unittest.TestCase):
    def test_segment_divisions_and_resets(self):
        ch, dis = v.split_cycle([(0, 2), (2, 4), (0, 4), (2, 2)])
        self.assertEqual(v.terminal(ch), 6)
        r = v.reduce_profile(dis, 3, 2.5)
        self.assertAlmostEqual(r["high"], 3.5)
        self.assertAlmostEqual(r["tail"], 1.375)
        self.assertAlmostEqual(r["unused"], 1.125)
        self.assertAlmostEqual(r["tail_capacity"], .5)
        self.assertAlmostEqual(r["deficit"], 1.375 - (27 - 2.5**3) / 9)
        with self.assertRaises(ValueError):
            v.terminal([(0, 4), (2, 3), (1, 3)])
        with self.assertRaises(ValueError):
            v.split_cycle(dis)

    def test_bidirectional_threshold_crossing_and_padding(self):
        a = [(.2, 3.5), (1.2, 2.5), (1.2, 2.5), (2.2, 3.5)]
        r = v.reduce_profile(a)
        self.assertAlmostEqual(r["high"], 3.25 + .7)
        self.assertAlmostEqual(r["tail"], 2.75)
        self.assertAlmostEqual(v.terminal(a), 6.7)

    def test_quadrature_independent_current_balance(self):
        # Integrate direct output current on a linear discharge. I_cell is unity.
        n = 20000
        s = 0.
        for i in range(n):
            vcell = 3 - (i + .5) / n
            iout = 1 / (1 + (3 - vcell) / (.85 * vcell))
            s += 3 * iout / n
        r = v.reduce_profile([(0., 3.), (1., 2.)])
        self.assertAlmostEqual(s, 2.5 - .15 * r["stage_in"], places=8)

    def test_sharp_bounds_and_noise(self):
        # Both endpoints of the moment interval are attainable with the same tail T and M.
        r = dict(bus_V=3., discard_below_V=0., tail=10., vmin=2., deficit=2.)
        lo, hi = e.stage_bounds(r, .85)
        self.assertAlmostEqual(lo, 6 * v.processed_fraction(2., 3., .85))
        self.assertAlmostEqual(hi, 10 * v.processed_fraction(2.4, 3., .85))
        rng = Random(357)
        for _ in range(80):
            pieces = [(rng.uniform(2, 3), rng.uniform(.1, 1)) for _ in range(30)]
            r["tail"] = sum(u * q for u, q in pieces)
            r["deficit"] = sum(u * q * (1-u/3) for u, q in pieces)
            lo, hi = e.stage_bounds(r, .85)
            actual = sum(u*q*v.processed_fraction(u, 3, .85) for u, q in pieces)
            self.assertLessEqual(lo, actual)
            self.assertLessEqual(actual, hi)

    def test_peak_against_grid(self):
        for eta in (.4, .7, .85, 1.):
            for floor in (1., 2., 2.5):
                direct = max(x * v.processed_fraction(x, 3, eta)
                             for x in (floor + (3-floor) * j/10000 for j in range(10001)))
                self.assertAlmostEqual(v.peak_watts(floor, 3, 1, eta), direct, places=7)

    def test_weak_cell_stops_first(self):
        avg = v.series_mean([(15, [(0, 4.), (2, 2.)]), (1, [(0, 4.), (1, 2.)])])
        self.assertEqual(avg[-1], (1, 47/16))
        self.assertAlmostEqual(16 * v.terminal(avg), 15 * 3.5 + 3)


class Audit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = e.read()
        cls.outputs = e.tables(cls.rows)

    def test_replay(self):
        self.assertEqual(len(self.rows), 38)
        svg = chart.render(self.outputs)
        ET.fromstring(svg)
        self.assertEqual((e.HERE / "delivery.svg").read_text(), svg)
        for k, rows in self.outputs.items():
            self.assertEqual((e.HERE / k).read_text(), e.encoded(rows))
        for r in self.rows:
            self.assertAlmostEqual(r["high"] + r["tail"] + r["unused"], r["discharge"], places=7)
            lo, hi = e.stage_bounds(r, .85)
            self.assertTrue(lo - 1.e-8 <= r["stage_in"] <= hi + 1.e-8)

    def test_full_cell_and_half_cell_disagree_above_three(self):
        c = self.outputs["comparisons.csv"]
        last = next(r for r in c if r["cycle"] == 400)
        self.assertAlmostEqual(last["full_gap"], 23.4416375)
        self.assertLess(last["high_gap"], -2.9)
        self.assertGreater(last["rescaled_high_gap_pct"], 0)
        for n in (50, 150):
            smaller = next(r for r in c if r["study"] == "Song1p5" and r["cycle"] == n)
            half = next(r for r in c if r["study"] == "SongRHT" and r["cycle"] == n)
            self.assertLess(smaller["high_gap"], -17)
            self.assertGreater(half["high_gap"], 10)

    def test_controls_and_failure(self):
        base = [r for r in self.outputs["sensitivity.csv"] if e.primary(r) and r["eta"] == .85]
        self.assertEqual(len(base), 7)
        self.assertGreater(min(r["gain_1pct_errors"] for r in base), 5)
        self.assertLess(min(r["gain_2pct_errors"] for r in base), 5)
        self.assertLess(max(r["avg_discharge_power_gain_pct"] for r in base), 0)
        self.assertTrue(all(r["out_over_in"] < r["comparison_out_over_in"] for r in base))
        self.assertGreater(min(r["conventional_boost95_gain_pct"] for r in base), 7)
        other = [r for r in self.outputs["conversion.csv"] if e.primary(r)]
        self.assertEqual(len(other), 9)
        self.assertLess(max(r["band_pct"] for r in other), .019)
        self.assertTrue(all(r["margin_vs_no_overhead_boost_pct"] < 0 for r in other))
        self.assertTrue(all(r["tail_pct"] > 29.7 for r in other if r["study"] == "Zheng14"))

    def test_all_cycle_bound(self):
        data = self.outputs["cumulative.csv"]
        self.assertEqual(len(data), 14)
        a, b, c, d = [r for r in data if r["cycles"] == 400]
        self.assertAlmostEqual(a["lower_gain_pct"], 11.04066278)
        self.assertGreater(c["lower_gain_pct"], 7)
        self.assertLess(b["lower_gain_pct"], 1)
        self.assertLess(d["lower_gain_pct"], 0)
        self.assertLess(a["gain_3pct_errors"], 5)
        for r in data:
            if r["cycles"] > 400:
                self.assertEqual(r["lower_gain_pct"], "")
            fraction = (1-r["reserve"]) * (1-(1-r["eta"]) * v.processed_fraction(2, 3, r["eta"]))
            self.assertAlmostEqual(r["lower_kWh_per_kg"], r["positive_kWh_per_kg"] * fraction)

    def test_series_table(self):
        import csv
        with (e.HERE / "series.csv").open() as stream:
            rows = list(csv.DictReader(stream))
        self.assertEqual(len(rows), 6)
        for r in rows:
            end_v = 2 if r["protocol"] == "4320" else 3
            self.assertAlmostEqual(float(r["pack_stop_V"]), 15*float(r["younger_stop_V"]) + end_v)
            self.assertGreater(float(r["unserved_pct"]), 3)
            self.assertGreater(float(r["pack_stop_V"]), 16*end_v)

    @unittest.skipUnless(os.getenv("F19X_SOURCE"), "set F19X_SOURCE for the original workbook replay")
    def test_source(self):
        import source
        cache = Path(os.environ["F19X_SOURCE"])
        for k, rows in source.summaries(cache).items():
            self.assertEqual((e.HERE / k).read_text(), e.encoded(rows))
        # Independently approximate weighted stage energy using a composite midpoint rule.
        for study, _, mode, _, _, dis, _ in source.profiles(cache):
            if mode == "4330" or study == "SongRHT":
                continue
            total = 0.
            for dq, a, b in v.segments(dis, [3]):
                if a + b < 6:
                    vals = (a + (b-a) * (j+.5)/16 for j in range(16))
                    total += dq / 16 * sum(x * (3-x) / (.85*x + 3-x) for x in vals)
            self.assertTrue(isclose(total, v.reduce_profile(dis)["stage_in"], rel_tol=1.e-6))


if __name__ == "__main__":
    unittest.main()
