"""C69–70 regression and independent checks. Set NIU_WORKBOOK for raw LP tests."""
import csv
from math import exp, inf, isfinite, log, sqrt
import os
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import optical_controls as controls


def result(name):
    with (controls.RESULTS / f'optical_controls_{name}.csv').open() as source:
        return list(csv.DictReader(source))


class ControlChecks(unittest.TestCase):
    def test_known_shift_and_forbidden_slope(self):
        rows = [(f, 1/sqrt(1+f*f), 3/sqrt(1+4*f*f))
                for f in (.1, .2, .5, 1, 2, 5, 10)]
        reg = controls.Registration(rows)
        self.assertAlmostEqual(reg.fixed(2), 1)
        self.assertAlmostEqual(reg.best(), 1)
        self.assertLess(reg.best(), reg.fixed(1))
        self.assertTrue(any(l <= 2+1e-12 and r >= 2-1e-12 for l, r in reg.ranges(1)))
        fast = [(1., 1., 1.), (100., .001, .001)]
        self.assertAlmostEqual(controls.Registration(fast).best(), sqrt(10))
        self.assertEqual(controls.gain_only(fast), 1)

    def test_continuous_search_vs_fixed(self):
        rows = [(1, 9, 8), (2, 7, 4), (10, 4, 2), (21, 2, 1.3), (100, 1, .4)]
        reg = controls.Registration(rows)
        scales = [exp((i/1000-1)*log(10)) for i in range(2001)]
        vals = [reg.fixed(s) for s in scales]
        self.assertGreaterEqual(min(vals)+1e-12, reg.best())
        self.assertLessEqual(min(vals), reg.best()*10**.00025)
        for k in (reg.best(), 1.15, 1.25):
            spans = reg.ranges(k)
            for scale, val in zip(scales, vals):
                self.assertEqual(val <= k+1e-12, any(l-1e-12 <= scale <= r+1e-12
                                                     for l, r in spans))

    def test_exact_circuit_and_nonidentifiability(self):
        # p=c+nu with c=1, q=2(p+3). Distinct p force slope 2 and intercept 6.
        pq = [(2., 10.), (3., 12.), (5., 16.)]
        self.assertAlmostEqual(controls.minimum_ratio(pq, 1), sqrt(1+3/2))
        for r in (2, 10, 1000):
            self.assertAlmostEqual(controls.circuit(pq, r), 1)
        self.assertGreater(controls.circuit(pq, 1.5), 1)
        self.assertGreater(controls.circuit(pq, 2, True), 1)
        self.assertGreater(controls.circuit(pq, 1), 1)
        with self.assertRaises(ValueError):
            controls.circuit(pq, .5)

    def test_absolute_peak_and_scale_invariance(self):
        rows = [(1., .2, 1.), (2., 1., .2), (3., .01, .01)]
        for sx, sy in [(1., 1.), (7., 1/3)]:
            scaled = [(f, x*sx, y*sy) for f, x, y in rows]
            self.assertAlmostEqual(controls.absolute_cost(scaled, 1), .4)
            self.assertAlmostEqual(controls.circuit(controls.reciprocal(scaled), 1),
                                   controls.gain_only(rows))

    def test_saved_results(self):
        costs = result('costs')
        self.assertEqual(len(costs), 45)
        group = {(row['pair'], row['model']): float(row['K']) for row in costs}
        for pair in {r['pair'] for r in costs}:
            self.assertEqual(group[pair, 'circuit_same'], group[pair, 'gain'])
            self.assertLessEqual(group[pair, 'circuit_best'], group[pair, 'circuit_reported'])
            self.assertLessEqual(group[pair, 'circuit_reported'], group[pair, 'gain'])
            self.assertEqual(group[pair, 'shape_best'],
                             max(group[pair, 'shape_X'], group[pair, 'shape_Y']))
        self.assertAlmostEqual(group['S19_enhanced_weak', 'gain'], 1.478572584)
        floors = result('floors')
        self.assertEqual(len(floors), 4)
        self.assertAlmostEqual(float(floors[-1]['ratio_infimum_5pct']), 2.389352989)
        self.assertEqual(len(result('ranges')), 16)

    def test_wrong_source(self):
        with self.assertRaises(ValueError):
            list(controls.read_pairs(Path(__file__)))


def lp_feasible(rows, ratio, k=1., eps=0.):
    """Primal LP in a, a*c, a*nu_i. For unbounded r, use a, b, a*p_i."""
    from scipy.optimize import linprog
    # Normalize each channel to its own peak. This only changes the free gain.
    xpeak, ypeak = (max(row[j] for row in rows) for j in (1, 2))
    mat, rhs = [], []
    for i, (f, x, y) in enumerate(rows):
        mx, my = (1., ratio**2) if isfinite(ratio) else (0., 1.)
        for u, mult, x_arm in ((x/xpeak, mx, True), (y/ypeak, my, False)):
            for bound, sign in ((u*k+eps, -1), (u/k-eps, 1)):
                if bound <= 0:
                    continue
                # X: (f X)^2 (a*c+a*nu) = a, Y: (f Y)^2 (r²*a*c+a*nu) = 1.
                z = sign*(f*bound)**2
                line = [-sign if x_arm else 0., z*mult] + [0.]*len(rows)
                line[i+2] = z
                mat.append(line)
                rhs.append(0. if x_arm else sign)
    sol = linprog([0.]*(len(rows)+2), A_ub=mat, b_ub=rhs, method='highs')
    if sol.status not in (0, 2):
        raise AssertionError(sol.message)
    return sol.success


def shape_lp_factor(rows, shift):
    """Minimize log K over unknown gain and one fitted log height per point."""
    from scipy.optimize import linprog
    points = sorted([(log(f), log(x), 0) for f, x, _ in rows]
                    + [(log(f*shift), log(y), 1) for f, _, y in rows])
    n = len(points)
    mat, rhs = [], []
    for i, (t, height, arm) in enumerate(points):
        for sign in (-1, 1):
            line = [0.]*n + [sign*arm, -1.]
            line[i] = sign
            mat.append(line)
            rhs.append(sign*height)
            if i:
                line = [0.]*(n+2)
                line[i-1], line[i] = sign, -sign
                mat.append(line)
                rhs.append(t-points[i-1][0] if sign > 0 else 0.)
    sol = linprog([0.]*(n+1)+[1.], A_ub=mat, b_ub=rhs,
                  bounds=(None, None), method='highs')
    if not sol.success:
        raise AssertionError(sol.message)
    return exp(sol.fun)


@unittest.skipUnless(os.getenv('NIU_WORKBOOK'), 'optional raw replay with xlrd and SciPy')
class RawChecks(unittest.TestCase):
    def test_independent_lp(self):
        path = Path(os.environ['NIU_WORKBOOK'])
        controls.run(path)
        for _, rows, ratio in controls.read_pairs(path):
            reg = controls.Registration(rows)
            spans = reg.ranges(reg.best())
            for shift in (1., ratio):
                self.assertAlmostEqual(shape_lp_factor(rows, shift), reg.fixed(shift))
            for left, right in spans:
                for shift in (left, sqrt(left*right), right):
                    self.assertAlmostEqual(shape_lp_factor(rows, shift), reg.best())
            for (_, right), (left, _) in zip(spans, spans[1:]):
                self.assertGreater(shape_lp_factor(rows, sqrt(left*right)), reg.best()+1e-6)
            for r in (1, ratio, inf):
                k = controls.circuit(controls.reciprocal(rows), r)
                eps = controls.absolute_cost(rows, r)
                for sign in (-1, 1):
                    self.assertEqual(lp_feasible(rows, r, k=k+sign*1e-5), sign > 0)
                    self.assertEqual(lp_feasible(rows, r, eps=eps+sign*1e-5), sign > 0)
            reverse = [(f, y, x) for f, x, y in rows]
            eps = controls.absolute_cost(reverse, inf)
            self.assertFalse(lp_feasible(reverse, inf, eps=eps-1e-5))
            self.assertTrue(lp_feasible(reverse, inf, eps=eps+1e-5))
            for eps in (.01, .02, .05, .1):
                r = controls.ratio_bound(controls.absolute_boxes(rows, eps))
                if isfinite(r) and r > 1:
                    self.assertFalse(lp_feasible(rows, r-1e-4, eps=eps))
                    self.assertTrue(lp_feasible(rows, r+1e-4, eps=eps))


if __name__ == '__main__':
    unittest.main()
