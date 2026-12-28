"""Check constructive bounds, first stops, adversarial reports and stored tables."""
import csv
from fractions import Fraction as R
from io import StringIO
from itertools import combinations, product
from random import Random
import unittest

from inverse import Family, Incompatible, Limit, Reading
from retime import Band, Meter, Trial, best_trial, choose_rate, extremes, lines, width_at
from surface import Surface
from planner import plan
from solve import HERE, RATES, SPEEDS, TARGET, fast_band, min_speed, readings, results
import simulate


class FirstStop(unittest.TestCase):
    def test_tables(self):
        for k, v in {**results(), **simulate.results()}.items():
            self.assertEqual((HERE / k).read_text(), v, k)
        with (HERE / "limits.csv").open() as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 70)
        self.assertEqual(sum(row["status"] == "incompatible" for row in rows), 7)

    def test_minimum_speed_and_fast_equivalence(self):
        for r, e in product(RATES, (0, 1)):
            rows = tuple(readings(r, e))
            m, i, j = min_speed(rows)
            self.assertEqual((i, j), (1, 2))
            with self.assertRaises(Incompatible):
                Family(rows, m - R(1, 10**8))
            for L in (m, *(x for x in SPEEDS if m <= x < r)):
                direct = Family(rows, L)
                cones = fast_band(r, e, L)
                for t in (0, 1, TARGET, 2, 24, 30):
                    self.assertEqual(direct.limits(t), cones.limits(t))

    def test_ties_first_meeting(self):
        for L in (1, 2):
            data = [Reading(0, 1, 1, 1)]
            f = Family(data, L)
            self.assertEqual(f.limits(0), Limit(0, 1, False, True))
            self.assertFalse(f.limits("0.5").closed_low)
            with self.assertRaises(Incompatible):
                f.witness(0, 0)
            with self.assertRaises(Incompatible):
                Family(data + [Reading(0, 3, 0, 0)], L)
            # Inventory exactly tracks consumption for [0,1]. Stop immediately.
            self.assertEqual(f.simulate(((R(0), R(0)), (R(1), R(1))), data[0]), 0)

    def test_censored_and_empty(self):
        self.assertEqual(Family([], 5, 10).limits(3), Limit(0, 10))
        f = Family([Reading(0, 2, 2, None)], 1, 8)
        self.assertEqual(f.limits(0), Limit(1, 8))
        self.assertEqual(f.limits(10), Limit(2, 8))
        with self.assertRaises(Incompatible):
            Family([Reading(0, 1, 101, None)], 2)
        with self.assertRaises(Incompatible):
            Family([Reading(0, 1, 3, 3), Reading(2, 5, 0, 1)], 0)

    def test_all_realized_endpoints(self):
        # Mix slow and fast, censored, exact, interval, coincident and impossible.
        random = Random(178)
        k = random.randint
        checked = 0
        for _ in range(220):
            rows = []
            for j in range(k(1, 4)):
                lo = k(0, 4)
                rows.append(Reading(k(0, 3), k(1, 4), lo, lo + k(0, 3) if k(0, 4) else None))
            try:
                f = Family(rows, k(0, 5), 5)
            except Incompatible:
                continue
            checked += 1
            for t in (0, R(5, 4), R(7, 2), 7):
                v = f.limits(t)
                for y, ok in ((v.low, v.closed_low), (v.high, v.closed_high),
                              ((v.low + v.high) / 2, True)):
                    if not ok:
                        with self.assertRaises(Incompatible):
                            f.witness(t, y)
                        continue
                    anchors = f.witness(t, y)
                    self.assertEqual(f.value(anchors, t), y)
                    for row in rows:
                        q = f.simulate(anchors, row)
                        self.assertGreaterEqual(q, row.low)
                        if row.high is not None:
                            self.assertLessEqual(q, row.high)
        self.assertGreater(checked, 70)


def intersection_width(band, t, trial):
    """Enumerate all report breakpoints via affine pair intersections.

    No inverse edge formula or adversarial pairs. Each of the two new
    target bounds has two slopes. The prior supplies constant pieces.
    """
    lim = band.limits(t)
    h, m, L = trial.start, trial.meter, band.speed
    u, v = L / m.slow, L / m.fast
    e, d = m.error, m.drift
    stop = band.stops(trial)
    lo, hi = stop.low - e, stop.high + e
    functions = [(R(0), lim.low), (R(0), lim.high), (R(1), -e), (R(1), e),
                 (1 - u, L * (t - h - d) - (1 - u) * e),
                 (1 - v, L * (t - h + d) + (1 - v) * e)]
    probes = {lo, hi, e, band.cap - e}
    for (a, b), (c, d) in combinations(functions, 2):
        if a != c:
            probes.add((d - b) / (a - c))
    return max(band.observe(trial, z).limits(t).width for z in probes if lo <= z <= hi)


class Retiming(unittest.TestCase):
    def test_all_reports(self):
        k = Random(1567).randint
        for _ in range(225):
            L = k(0, 5)
            t = R(k(0, 8), 2)
            r = k(L + 1, L + 8)
            d, e = R(k(0, 3), 3), R(k(0, 7), 4)
            m = Meter(r, r + k(0, 2), d, e)
            trial = Trial(R(k(0, 18), 4) + d, m)
            band = Band(L, 8, ((k(0, 5), k(0, 4)),), ((k(0, 5), k(4, 8)),))
            adv = extremes(band, t, trial)
            self.assertEqual(intersection_width(band, t, trial), adv.width)
            self.assertEqual(band.observe(trial, adv.report).limits(t), Limit(adv.low, adv.high))
            if m.fast == m.slow:
                self.assertEqual(adv.width, width_at(band, t, trial))
            self.assertEqual(adv.width, min(band.limits(t).width, max(
                slope * (t - trial.start) + c for slope, c in lines(band, t, m))))
            best = best_trial(band, t, m)
            self.assertLessEqual(intersection_width(band, t, best), adv.width)
            s = band.stops(trial)
            for z in (s.low - e - R(1, 10**6), s.high + e + R(1, 10**6)):
                with self.assertRaises(Incompatible):
                    band.observe(trial, z)

    def test_rate_and_time_optimization(self):
        for t, d, e, a, b in product((0, 1, 3), (0, R(1, 8)), (0, R(1, 4)), (0, 2), (3, 5)):
            band = Band(2, 5, ((t, a),), ((t, b),))
            pick = choose_rate(band, t, Meter(3, 7, d, e))
            opt = width_at(band, t, pick)
            for i in range(12, 29):
                m = Meter.fixed(R(i, 4), d, e)
                competitor = best_trial(band, t, m)
                self.assertLessEqual(opt, width_at(band, t, competitor))
                for j in range(12):
                    self.assertLessEqual(opt, width_at(band, t, Trial(d + R(j, 3), m)))

    def test_uncertain_rate_shift(self):
        b = Band(60, 100, ((1, 20),), ((1, 70),))
        m = Meter(75, 125, "1/60", "0.25")
        midpoint = Trial("0.55", m)
        exact = best_trial(b, 1, m)
        self.assertLess(extremes(b, 1, exact).width, extremes(b, 1, midpoint).width)

    def test_rate_surface(self):
        k = Random(2026).randint
        for _ in range(180):
            L, K = k(0, 3), R(k(0, 10), 4)
            t, ref = k(0, 4), k(1, 10)
            r = L + k(1, 6)
            m = Meter.fixed(r, R(k(0, 3), 5), R(k(0, 5), 5))
            trial = Trial(m.drift + R(k(0, 9), 3), m)
            floor = ((k(0, 4), k(1, 8), k(0, 4)),)
            roof = ((k(0, 4), k(1, 8), k(4, 8)),)
            model = Surface(L, K, 8, floor, roof)
            adv = model.challenge(t, ref, trial)
            self.assertEqual(model.width(t, ref, trial), adv.width)
            self.assertEqual(model.observe(trial, adv.report).limits(t, ref), Limit(adv.low, adv.high))
            self.assertLessEqual(model.width(t, ref, model.select(t, ref, [m])), adv.width)
            if not K:
                self.assertEqual(model.width(t, ref, trial), width_at(model.section(ref), t, trial))

    def test_example_accepted_then_conflict(self):
        data = (HERE / "example.csv").read_text()

        def apply(s):
            return plan(StringIO(s), speed=65, penalty="0.3", cap=100, target=TARGET,
                        reference=75, rates=[75, 100, 125, 150], drift="1/60", error="1/4")

        result = apply(data)
        self.assertEqual(result["width_pp"], R(1181, 120))
        self.assertEqual(result["candidate"]["rate_pp_h"], 75)
        self.assertEqual(result["worst_case"]["width_pp"], R(19493, 3600))
        for invalid in ("1,125,0,0,81", "1,125,0,0,", "1,125,0", "1,65,0,0,20"):
            with self.assertRaisesRegex(ValueError, "Reading 3 rejected"):
                apply(data + invalid + "\n")
        with self.assertRaises(ValueError):
            apply(data.replace("_h", "_s"))

    def test_scope(self):
        for args in ((0, 1), (1, 2, -1), (2, 1), (1, 2, 0, -1)):
            with self.assertRaises(ValueError):
                Meter(*args)
        with self.assertRaises(ValueError):
            Band(2).observe(Trial(0, Meter.fixed(2)), 5)
        with self.assertRaises(ValueError):
            Surface(2, 1).observe(Trial(0, Meter(3, 5)), 3)
        with self.assertRaises(TypeError):
            Meter.fixed(5.123)
        with self.assertRaises(ValueError):
            Trial(0, Meter.fixed(3, "0.1"))
        with self.assertRaises(Incompatible):
            Band(2, 5, ((1, 3),), ((0, 0),))
        with self.assertRaises(Incompatible):
            Surface(2, 1, 5, ((1, 3, 3),), ((1, 4, 1),))

    def test_stress_outcomes(self):
        rows = list(csv.DictReader(StringIO(simulate.challenge())))
        for case in ("model", "allow_rate", "in_bounds"):
            selected = [r["result"] for r in rows if r["case"] == case]
            self.assertEqual(selected, ["inside"] * 12)
        for case in ("too_little_rate", "slows_on_use"):
            selected = [r for r in rows if r["case"] == case and r["step"] == "6"]
            self.assertEqual([r["result"] for r in selected], ["outside"] * 2)
        self.assertEqual([r["step"] for r in rows if r["result"] == "rejected"], ["4", "4"])


if __name__ == "__main__":
    unittest.main()
