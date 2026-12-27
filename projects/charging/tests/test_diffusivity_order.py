"""C39. Offline analytical controls and independent series checks."""
import csv
from decimal import Decimal, localcontext
from fractions import Fraction as F
import math
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import diffusivity_order as d


class DiffusivityOrder(unittest.TestCase):
    def test_single_particle_and_scale(self):
        # A has diameter 2, B has diameter 3. Scaled diameters coincide at 9/4.
        ds, a, b = (1, 2, 3, 4), (0, 7, 0, 0), (0, 0, 11, 0)
        limits = d.order_tests(ds, a, b)
        for k, v in limits.items():
            self.assertEqual(v, 0 if k == 'short_quadratic' else F(9, 4))
        left, right = d.population(ds, a), d.population(ds, b)
        for length in (.03, .15, .4, 1.5):
            self.assertAlmostEqual(d.crossover(left, right, length), 2.25, places=12)
            self.assertLess(d.gap(left, right, length, 2), 0)
            self.assertGreater(d.gap(left, right, length, 3), 0)
        with self.assertRaises(ValueError):
            d.population((1, 3, 2), (0, 1, 0))
        with self.assertRaises(ValueError):
            d.population((1, 3), (0, 0))

    def test_quantile_bounds_by_replicating_masses(self):
        ds, a, b = (1, 3, 5), (1, 3, 2), (2, 1, 1)
        xa, xb = [[F(1, diameter) for diameter, weight in zip(ds, h)
                   for _ in range(12*weight//sum(h))][::-1] for h in (a, b)]
        limits = d.order_tests(ds, a, b)
        self.assertEqual(limits['fosd_sufficient'], max((x/y)**2 for x, y in zip(xa, xb)))
        self.assertEqual(limits['concave_sufficient'],
                         max((sum(xa[:i])/sum(xb[:i]))**2 for i in range(1, 13)))
        self.assertEqual(limits['short_limit'], (sum(xa)/sum(xb))**2)
        self.assertEqual(limits['long_limit'], (xa[0]/xb[0])**2)
        left, right = d.population(ds, a), d.population(ds, b)
        grid = (.03, .15, .4, 1.5)
        self.assertEqual(d.grid_maxima(left, right, grid)[1],
                         max(grid, key=lambda l:d.crossover(left, right, l)))

    def test_direct_enclosures(self):
        # Decimal.exp is independent of the integer squaring procedure.
        with localcontext() as ctx:
            ctx.prec = 80
            for num in (1, 7, 36, 155, 1200):
                x = Decimal(num)/19
                lo, hi = d.exponential(F(num, 19))
                exact = (-x).exp()
                self.assertLessEqual(Decimal(lo)/d.SCALE, exact)
                self.assertGreaterEqual(Decimal(hi)/d.SCALE, exact)
            for num in (1, 4, 25, 50):
                t = Decimal(num)/10
                series = sum((-(n*n)*t).exp()/(n*n) for n in range(1, 150))
                low, high, _, _ = d.enclosed([(F(1), F(1))], F(num, 10))
                self.assertLessEqual(Decimal(low.numerator)/low.denominator/d.SCALE, series)
                self.assertGreaterEqual(Decimal(high.numerator)/high.denominator/d.SCALE, series)
            with self.assertRaises(ArithmeticError):
                d.certify((1,), (1,), (1,), F(2), F(3))

    def test_certificate_on_single_size(self):
        # True all-time threshold is 1. Force both early and late comparisons.
        self.assertGreater(d.certify((20,), (1,), (1,), F(1, 2), F(2)), 0)

    def test_released_aggregates(self):
        with d.OUTPUT.open() as f:
            rows = {float(r['length_um']):r for r in csv.DictReader(f)}
        with d.ch.OUTPUT.open() as f:
            for old in csv.DictReader(f):
                r = rows[float(old['length_um'])]
                self.assertAlmostEqual(float(r['gap_equal']), float(old['reported_label']), places=11)
        self.assertEqual(len(rows), 10)
        self.assertEqual(max(rows, key=lambda l:float(rows[l]['gap_equal'])), 1.035)
        self.assertEqual(max(rows, key=lambda l:float(rows[l]['critical_ratio'])), 1.155)
        for length, r in rows.items():
            self.assertEqual(float(r['gap_ratio_095']) > 0, float(r['critical_ratio']) < .95)
            self.assertGreater(float(r['gap_equal']), 0)
            self.assertLess(float(r['critical_ratio']), float(r['all_time_upper']))
            self.assertLess(float(r['all_time_upper']), float(r['concave_sufficient']))
            self.assertLessEqual(float(r['concave_sufficient']), float(r['fosd_sufficient']))
            self.assertLess(float(r['short_quadratic']), 0)
        for l, sign in ((.5, 1), (1., -1), (2., 1)):
            self.assertGreater(sign*float(rows[l]['gap_ratio_095']), 0)


if __name__ == '__main__':
    unittest.main()
