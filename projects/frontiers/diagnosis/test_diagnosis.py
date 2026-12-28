"""Independent numerical checks and complete offline certificate replay."""
import math
from fractions import Fraction
import unittest

import diagnosis as d
import followup


class Diagnosis(unittest.TestCase):
    def test_enclosures(self):
        for q in [0, 1, d.P//3, d.P-10000, d.P]:
            for n in (0, 1, 5, 13, 131):
                exact = d.P*Fraction(q, d.P)**n
                l, r = d.power(q, n)
                self.assertLessEqual(l, exact)
                self.assertGreaterEqual(r, exact)
        # Small difference from one raised to a large integer.
        l, r = d.power(d.P-10**10, 36_000_000)
        approx = math.exp(36_000_000*math.log1p(-1e-8))
        self.assertLessEqual(l/d.P, approx)
        self.assertGreaterEqual(r/d.P, approx)

    def test_free_offset_and_rejections(self):
        ticks = [3, 6, 9]
        modes = [(d.P//2, 64*d.W)]
        data = [8*d.U, d.U, d.U//8]
        self.assertTrue(d.feasible(ticks, [x+817*d.U for x in data], modes, 0))
        self.assertFalse(d.feasible(ticks, data, [], 100))
        # Increasing voltage contradicts a sum of positive decays plus decline.
        self.assertTrue(d.excluded(ticks, data[::-1], [-1, 0, 1], 100))
        # The contrast q^3-q^6 peaks at 1/4, so the cap allows a 50 mV fall.
        c = [1, -1, 0]
        for drop, expected in [(49, False), (51, True)]:
            self.assertEqual(d.excluded(ticks, [drop*d.U, 0, 0], c, 100), expected)
        with self.assertRaises(ValueError):
            d.excluded(ticks, data, [1, 0, 0], 100)

    def test_pure_line_optimum(self):
        for delta in (.5, 10., 80., 125.):
            k = -math.log1p(-delta/200)
            exact = d.bend(delta, 200)
            values = [200*(-math.expm1(-k*t/10000))-delta*t/10000 for t in range(10001)]
            self.assertAlmostEqual(exact, max(values)-min(values), places=6)
            # Competing endpoint changes and unequal mode mixtures.
            for j in range(1, 100):
                r = j/100
                curve = [200*(1-r*math.exp(-.1*t/800)-(1-r)*math.exp(-2*t/800))
                         -delta*t/800 for t in range(801)]
                self.assertGreaterEqual(max(curve)-min(curve), exact)
        self.assertAlmostEqual(d.crossover(200, .1), 24.496817, places=6)
        with self.assertRaises(ValueError):
            d.bend(150, 200)

    def test_full_replay_and_independent_zero_drift(self):
        tables = d.outputs()
        for name, table in tables.items():
            saved = (d.ROOT/name).read_text().splitlines()
            self.assertEqual(saved, [','.join(map(str, row)) for row in table])
        cases = tables['cases.csv'][1:]
        baseline = {int(r['id']): r for r in d.load('compatibility_cases') if r['cap']=='200'}
        for i, name, err, status, *others in cases:
            self.assertEqual(name, baseline[i]['file'])
            self.assertEqual(status, {'fit':'fit','excluded':'out'}[baseline[i]['u'+str(err)]])
            self.assertNotIn('?', others)
            # Any two feasible drift values imply feasibility between them.
            labels = [status]+others
            good = [i for i, x in enumerate(labels) if x == 'fit']
            if good:
                self.assertTrue(all(x=='fit' for x in labels[min(good):max(good)+1]))
        self.assertIn(['all',100,1.0,248,229,5,1,13,0], tables['counts.csv'])
        self.assertEqual(followup.check(), (d.ROOT/'alternatives.csv').read_text())


if __name__ == '__main__':
    unittest.main()
