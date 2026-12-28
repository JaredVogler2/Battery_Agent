"""F20 independent checks. No equipment or network access."""
import sys
import unittest
from dataclasses import replace
from itertools import product
from certify import (F, HERE, TRIALS, LAG, STAMP, Step, Line, zhang, lower,
                     positive, upper)
from planner import Band, Trial, observe
from histories import Paths
sys.path.insert(0, str(HERE.parent))
from campaign import Campaign


def independent(lines, level, high, count):
    """Issue starts only under the simple affine certificate."""
    child = lines.child
    if child(level) >= high:
        return ()
    return lines.starts(level, high, count)


class TestCampaign(unittest.TestCase):
    def test_physical(self):
        checks = 0
        for order, minutes in TRIALS:
            certificate = positive(order, minutes)
            s, _, f, _ = certificate[0]
            self.assertGreaterEqual(f(s.w.a), s.w.b)
            checks += sum(row[-1] for row in certificate)
        self.assertEqual(checks, 130)

    def test_parent_continuations(self):
        """Covers exact thresholds and narrowed subintervals of different sizes."""
        for order, minutes in TRIALS:
            c = Campaign(order, 60*minutes)
            cert = positive(order, minutes, False)
            for i, (s, _, f, _) in enumerate(cert):
                w = s.w
                if i == 0:
                    self.assertEqual(c.slack, s.slack)
                ticks = {w.a, w.b-w.d, f.inverse(w.b), s.child.inverse(w.b)}
                ticks.update(w.a+(w.b-w.d-w.a)*F(k, 5) for k in range(1, 5))
                for low in sorted(ticks):
                    if not w.a <= low < w.b-w.d:
                        continue
                    high = min(w.b, f(low))
                    for top in (high, (high+s.child(low))/2):
                        if not low+w.d < top <= high:
                            continue
                        band = Band(w.g.L, w.g.cap,
                                    ((w.g.target, low-w.g.mismatch),),
                                    ((w.g.target, top+w.g.mismatch),))
                        got = c.next_starts(i, band)
                        want = independent(s, low, top, order[i])
                        if not want:
                            # A previously solved group can use any redundant query.
                            self.assertGreaterEqual(s.child(low), top)
                            continue
                        self.assertEqual([h for h, _ in got], list(want))
                        for h, sec in got:
                            self.assertLessEqual(abs(h*3600-sec), F(1, 2))
                            self.assertGreaterEqual(F(sec-60, 3600)+F(minutes, 60),
                                                    c.decision_age)

    def test_variable_round_relaxation(self):
        w = zhang()[0]
        c = F(".684")
        five, four, t, gap, close, span = lower()
        self.assertLess(five, w.b)
        self.assertLess(four, F(".8878"))
        self.assertGreater(60*span, F("166.41"))
        self.assertEqual(gap, (c+w.D)/w.g.meter.fast+LAG)
        self.assertEqual(t+2*gap, close+span)
        self.assertEqual(float(60*t), 308.944)
        # Check the relaxed bounds dominate every preassigned order with
        # up to the same number of groups, at both endpoints.
        for n in (4, 5):
            support = upper(w, c, n, 3)
            for depth in range(1, 4):
                for order in product(range(1, n+1), repeat=depth):
                    if sum(order) != n:
                        continue
                    child = Line(F(1), w.d)
                    for k in reversed(order):
                        child = Step(w, child, None).words(k)["R"*k]
                    for value in (c, w.b-w.d):
                        self.assertGreaterEqual(support(value), child(value))

    def test_prefix_and_canonical_delay(self):
        """Replay the restricted priors, prescribed pilots, and late matching.

        t_star may cross either the prefix boundary or the first-stop time.
        """
        w, band, data = zhang()
        g, m, c = w.g, w.g.meter, F(".684")
        survived = set()
        for M in (F(".8878"), w.b):
            pivot = g.target-(M-c)/g.L
            # Clipping to the old band at c yields a shared prefix.
            self.assertLessEqual(band.limits(pivot).low, c)
            self.assertGreaterEqual(band.limits(pivot).high, c)
            for v in (c, (M-w.d+c)/2, M-w.d):
                # Enforce c at the pivot. Equal ramp slope plus the cap on
                # the inner interval ensures both witness curves share it.
                p = Paths(replace(w, b=M), band, c, v)
                self.assertEqual(len(list(p.old(data))), 18)
                for i in (0, 1, 2):
                    self.assertEqual(p.specimen(i, pivot), c)
                early = w.age(M-(1-w.B)*c-w.j-(1-w.B)*w.D)
                for h in [m.drift, early, early+F(1, 120), pivot+m.drift-(c+w.D)/m.fast,
                          w.age(w.X(v)), w.age(w.Y(v)), g.target]:
                    if w.Y(v) < w.lead(h) < w.X(v):
                        continue
                    threshold = h-m.drift+(c+w.D)/m.fast
                    if threshold < pivot:
                        q = p.specimen(0, h-m.drift, m.fast)
                        end = h-m.drift+q/m.fast
                        self.assertLess(end, pivot)
                        self.assertTrue(all(p.specimen(i, end) == q for i in (1, 2)))
                        survived.add("prefix")
                        continue
                    if h <= early:
                        end = threshold
                        survived.add("pilot")
                    elif w.lead(h) >= w.X(v):
                        q = p.specimen(2, h-m.drift, m.fast)
                        fast = h-m.drift+q/m.fast
                        end = max(fast, threshold)
                        survived.add("delayed" if end > fast else "early")
                    else:
                        q = p.specimen(1, h+m.drift, m.slow)
                        end = h+m.drift+q/m.slow
                        survived.add("late")
                    self.assertGreaterEqual(end, threshold)
                    low, high = (p.specimen(i, end) for i in (1, 2))
                    self.assertLessEqual(high-low, w.D)
                    z = (high+low)/2 if h > early else c+m.error
                    if h <= early:
                        self.assertLessEqual(end, pivot+w.D/g.L)
                    for i, q in enumerate((low, high), 1):
                        self.assertLessEqual(abs(q-z), m.error)
                        start = min(h+m.drift, end-q/m.fast)
                        r = q/(end-start)
                        self.assertGreaterEqual(start, h-m.drift)
                        self.assertLessEqual(r, m.fast)
                        self.assertGreaterEqual(r, m.slow)
                        self.assertEqual(p.specimen(i, start, r), q)
                    # The original (untrimmed) update must preserve both targets.
                    state = observe(band, Trial(h, m), z, g.mismatch, end, 0)
                    bounds = state.limits(g.target)
                    self.assertLessEqual(bounds.low, v-g.mismatch)
                    self.assertGreaterEqual(bounds.high, v+w.d+g.mismatch)
        self.assertEqual(survived, {"prefix", "pilot", "late", "early", "delayed"})


if __name__ == "__main__":
    unittest.main()
