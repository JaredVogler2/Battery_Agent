"""Independent optimization over the eight silicon-access histories."""
import csv
import itertools
import os
from pathlib import Path
import unittest

import numpy as np
from scipy.optimize import linprog
import rate_return as rr


def minimum_101(intervals, s, K, eta):
    # Variables are eight history probabilities, three Si charges and three
    # non-Si charges, with all charges normalized to the starting Si mass.
    patterns = list(itertools.product((0, 1), repeat=3))
    eye = np.eye(14)
    x = np.asarray(patterns).T @ eye[:8]
    q, n = eye[8:11], eye[11:]
    lhs = []
    rhs = []
    for t, (low, _, high) in enumerate(intervals):
        lhs.extend((q[t]+n[t], -q[t]-n[t], q[t]-rr.M*x[t]))
        rhs.extend((high, -low, 0))
    lhs.append(eta * rr.M * x[1] - q[1])
    rhs.append(0)
    result = linprog(eye[patterns.index((1, 0, 1))], A_ub=lhs, b_ub=rhs,
                     A_eq=[eye[:8].sum(axis=0)], b_eq=[1],
                     bounds=[(0, 1)]*8 + [(0, None)]*3 + [(0, K*(1-s)/s)]*3,
                     method='highs')
    if not result.success:
        raise AssertionError(result.message)
    return result.fun


class TestReturn(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = rr.digitize(csv.DictReader((rr.HERE/'pixels.csv').read_text().splitlines()))

    def test_tables(self):
        rr.run()
        self.assertEqual(len(self.data), 20)
        self.assertEqual(len(list(rr.scenarios(self.data))), 36)

    def test_control(self):
        rows = list(rr.comparisons(self.data))
        for i, _, _ in rr.TRIPLES:
            p, _, _, h = [r for r in rows if r['before'] == i]
            self.assertGreater(p['change_low'] - h['change_high'], 93)
            self.assertGreater(p['ratio_low'], h['ratio_high'])
            self.assertGreater(h['C'], p['C'])

    def test_full_lp(self):
        for r in rr.scenarios(self.data):
            values = [self.data[r['material'], r[key]] for key in ('early','fast','late')]
            actual = minimum_101(values, r['s'], r['K'], r['eta'])
            self.assertAlmostEqual(r['fraction_101_min'], actual, places=9)
            self.assertEqual(actual > 1e-8, r['eta'] > r['eta_star'])
            self.assertEqual(actual > 1e-8, r['K'] < r['K_star'])

    def test_no_switch_center_fit(self):
        # Every sampled Si element available throughout, eta=.03, nuisance zero.
        for (m, i), (_, y, _) in self.data.items():
            if m in rr.SILICON:
                self.assertLessEqual(y, rr.M)
                self.assertGreaterEqual(y, .03*rr.M if i in (23,24) else 0)

    def test_limits(self):
        f = lambda eta: rr.analyze(rr.M, rr.M/2, rr.M, .55, 0, eta)['fraction_101_min']
        self.assertEqual(f(0), 0)
        self.assertEqual(f(.5), 0)
        self.assertEqual(f(1), .5)
        self.assertIsNone(rr.analyze(1, 1, 1, .7, 500, .2)['eta_star'])
        with self.assertRaises(ValueError):
            rr.analyze(rr.M+1, 0, 1, .7, 0, .5)

    @unittest.skipUnless(os.getenv('YUCA_SOURCE'), 'set YUCA_SOURCE for image replay')
    def test_source(self):
        rr.run(Path(os.environ['YUCA_SOURCE']))


if __name__ == '__main__':
    unittest.main()
