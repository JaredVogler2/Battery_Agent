"""Offline tests of the F20 path, grid counts and continuous history checks."""
from collections import Counter
from dataclasses import replace
from itertools import combinations
from random import Random
import unittest

from grid import R, Game, Meter, HERE, Window, zhang
from histories import Paths
from planner import Band, Trial, observe
from record import clearance, pack, tables


def exhaustive(w, seconds, phase):
    """Small-grid control. Enumerate every subset, no greedy rule."""
    lead = w.lead(R(phase)/3600)
    step = w.gap(seconds)
    cap = w.lead(w.g.meter.drift)
    lo = w.Y(w.a)
    hi = min(w.X(w.b-w.d), cap)
    x = hi-(hi-lead) % step
    hits = []
    while x >= lo:
        hits.append(((x-w.X(0))/w.B, (x-w.Y(0))/w.A))
        x -= step
    for k in range(1, len(hits)+1):
        for subset in combinations(hits, k):
            end = w.a
            for a, b in sorted(subset):
                if a <= end:
                    end = max(end, b)
            if end >= w.b-w.d:
                return k
    return None


class TestPath(unittest.TestCase):
    def test_saved(self):
        for key, value in tables().items():
            self.assertEqual(value, (HERE/key).read_text())

    def test_meter_slack_needed(self):
        g = Game(1, 1, 1, Meter(2, 2, R(".025"), R(".04")), 0)
        w = Window(g, R(".48"), 1, R(".125"))
        w = replace(w, d=clearance(w, 2)[0])
        self.assertEqual(w.d, R(26, 175))
        self.assertEqual(w.base(), w.a)
        band = Band(1, 1, ((1, w.a),))
        ps = list(pack(w, band, 2))
        p = ps[-1][0]
        self.assertEqual(p.slack, R(1, 700))
        mode, base, low, high = p.play(R(411, 1400))
        self.assertEqual(mode, "visible")
        self.assertEqual((base.charge, high.charge), (w.a, R(391, 700)))
        self.assertEqual({s.report for s in (base, low, high)}, {R(".52")})
        self.assertEqual({s.end for s in (base, low, high)}, {p.cutoff})

    def test_nominal_whole_minutes(self):
        w, band, data = zhang()
        d, x, v = w.floor(60)
        p = Paths(replace(w, d=d), band, w.a, v)
        self.assertEqual(60*w.age(x), 247)
        self.assertEqual(p.w.X(v), w.lead(R(246, 60)))
        self.assertGreater(d, w.d)
        self.assertEqual(len(list(p.old(data))), 18)
        modes = Counter()
        posterior = band
        for minute in range(1, 401):
            h = R(minute, 60)
            mode, base, low, high = p.play(h)
            modes[mode] += 1
            self.assertEqual((low.report, low.end), (high.report, high.end))
            if min(base.end, low.end) <= p.cutoff:
                self.assertEqual((base.report, base.end), (low.report, low.end))
            if minute in (246, 247):
                posterior = observe(posterior, Trial(h, w.g.meter), low.report,
                                    w.g.mismatch, low.end, 0)
        self.assertEqual(set(modes), {"visible", "silent", "bridge", "late"})
        res = posterior.limits(w.g.target)
        self.assertLessEqual(res.low, v-w.g.mismatch)
        self.assertGreaterEqual(res.high, v+d+w.g.mismatch)
        with self.assertRaises(ValueError):
            p.play(R(493, 120))  # inside the open separating interval

    def test_continuous_controls(self):
        for half, n in ((R("6.8"), 49), (1, 22), (0, 20)):
            w, band, _ = zhang(half)
            pairs = list(pack(w, band, n-1))
            self.assertEqual(len(pairs), n)
            self.assertGreater(pairs[-1][0].w.d, w.d)
            self.assertLessEqual(clearance(w, n)[0], w.d)
            self.assertTrue(all(p.w.a == p.c for p, _, _ in pairs))
        w = zhang()[0]
        d, dt, de = clearance(w, 49)
        self.assertAlmostEqual(float(dt), .034725468, places=8)
        self.assertAlmostEqual(float(de), .009112608, places=8)
        for fixed in (zhang(drift_s=60+dt), zhang(error_mah=10+de)):
            self.assertEqual(clearance(fixed[0], 49)[0], fixed[0].d)
        self.assertAlmostEqual(float(1000*(d+2*w.g.mismatch)), 99.992468926)

    def test_phase_sweep(self):
        w = zhang()[0]
        self.assertEqual(w.phases(31), (66, None, R(573, 3410)))
        self.assertEqual(w.phases(1), (50, 50, 0))
        self.assertEqual(w.phases(32), (None, None, 1))
        self.assertIsNone(w.count(60))
        self.assertEqual(zhang(1)[0].count(60), 30)

    def test_small_grids(self):
        rng = Random(12017)
        cases = 0
        for _ in range(140):
            # T sometimes equals the earliest guaranteed accessible time.
            slow = R(rng.randrange(11, 51), 10)
            fast = slow+R(rng.randrange(11), 10)
            drift = R(rng.randrange(6), 100)
            e = drift*fast*rng.randrange(6)/5
            T = 2*drift+1/slow+R(rng.randrange(3), 4)
            g = Game(1, 1, T, Meter(slow, fast, drift, e), 0)
            a = R(rng.randrange(5), 20)
            d = max(2*e, R(rng.randrange(1, 10), 25))
            if d >= 1-a:
                continue
            w = Window(g, a, 1, d)
            tick = rng.randrange(500, 3000)
            best, worst, _ = w.phases(tick)
            for phase in (0, R(tick, 3), R(rng.randrange(tick))):
                n = exhaustive(w, tick, phase)
                self.assertEqual(n, w.count(tick, phase))
                floor, x, v = w.floor(tick, phase)
                self.assertEqual(n is None, floor > d)
                if n is not None:
                    self.assertLessEqual(best, n)
                    self.assertTrue(worst is None or n <= worst)
                else:
                    self.assertIsNone(worst)
                if floor < 1-a:
                    self.assertIsNotNone(exhaustive(replace(w, d=floor), tick, phase))
                if floor > w.D:
                    self.assertLessEqual(v+floor, 1)
                    self.assertLessEqual(x, w.A*v-(1-w.A)*(floor-w.D)+w.j)
                    if x+w.gap(tick) <= w.lead(drift):
                        self.assertGreaterEqual(x+w.gap(tick),
                                                w.B*v+floor-w.j-(1-w.B)*w.D)
                    self.assertEqual((w.lead(phase/3600 if phase else 0)-x)
                                     % w.gap(tick), 0)
                cases += 1
        self.assertGreater(cases, 380)

    def test_random_paths(self):
        rng = Random(497)
        cases = 0
        for _ in range(180):
            slow = R(rng.randrange(11, 81), 10)
            fast = slow+R(rng.randrange(6), 5)
            drift = R(rng.randrange(5), 50)
            error = fast*drift*rng.randrange(5)/4
            u = R(rng.randrange(4), 20)
            g = Game(1, 2, 2, Meter(slow, fast, drift, error), 0, u)
            a, b = R(rng.randrange(2, 7), 10), R(3, 2)
            d = max(2*error, R(rng.randrange(1, 5), 10))
            if d >= b-a:
                continue
            w = Window(g, a, b, d)
            lag = R(rng.randrange(11), 10)
            c = w.base(lag)
            if c >= b-d:
                continue
            v = c+(b-d-c)*rng.randrange(10)/10
            band = Band(1, 2, ((2, a-u),), ((2, b+u),))
            p = Paths(w, band, c, v, lag)
            for h in (drift, w.age(w.X(v)), w.age(w.Y(v)), R(3)):
                if h < drift:
                    continue
                _, base, low, high = p.play(h)
                self.assertEqual((low.end, low.report), (high.end, high.report))
                if min(base.end, low.end) <= p.cutoff:
                    self.assertEqual((base.end, base.report), (low.end, low.report))
                cases += 1
        self.assertGreater(cases, 350)


if __name__ == "__main__":
    unittest.main()
