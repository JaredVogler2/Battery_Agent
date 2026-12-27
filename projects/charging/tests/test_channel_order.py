"""Independent finite checks for C38. No workbook required."""
import csv
from itertools import product
import math
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import channel_order as ch


class Channels(unittest.TestCase):
    def test_greedy_against_all_weight_and_size_choices(self):
        ds = (1., 3., 12.)
        a, b = (2, 4, 6), (6, 4, 2)
        length = .35
        # Half-rounding units. The total is integral and all vertices of a box
        # intersected with the fixed-sum plane have integer coordinates.
        def vertices(xs):
            return [v for v in product(*(range(k-1, k+2) for k in xs)) if sum(v) == 12]

        def series(d):
            return 1-6/math.pi**2*sum(math.exp(-(n*math.pi*2*length/d)**2)/n**2
                                      for n in range(1, 501))

        def uptake(weights, us):
            return sum(w*u for w, u in zip(weights, us))/12

        left = (1/math.sqrt(3), math.sqrt(3), 6)
        right = (math.sqrt(3), 6, 24)
        corners = list(product(*[(series(x), series(y)) for x, y in zip(left, right)]))
        labels = tuple(map(series, ds))
        pairs = list(product(vertices(a), vertices(b)))
        fixed = min(uptake(y, labels)-uptake(x, labels) for x, y in pairs)
        common = min(uptake(y, u)-uptake(x, u) for x, y in pairs for u in corners)
        independent = min(uptake(y, v)-uptake(x, u) for x, y in pairs
                          for u, v in product(corners, repeat=2))
        p = ch.extreme(a, True, True, 12)
        q = ch.extreme(b, False, True, 12)
        for actual, expected in zip(ch.margins(ds, p, q, length), (fixed, common, independent)):
            self.assertAlmostEqual(actual, expected, places=13)

    def test_rounding_and_order(self):
        self.assertEqual(ch.extreme((0, 2, 8), True, True, 10), [0, 3, 7])
        self.assertEqual(ch.extreme((0, 2, 8), True, False, 10), [1, 2, 7])
        self.assertEqual(ch.extreme((0, 2, 8), False, False, 10), [0, 1, 9])
        self.assertEqual(min(ch.cdf_gap((1, 2, 4), (4, 2, 1))), 0)
        self.assertLess(min(ch.cdf_gap((2, 3, 4), (1, 5, 3))), 0)
        with self.assertRaises(ValueError):
            ch.extreme((0, 2), True, True, 8)
        with self.assertRaises(ValueError):
            ch.edges([1, 2, 2])

    def test_mixing_threshold(self):
        self.assertEqual(ch.threshold(-1, -2), 0)
        self.assertEqual(ch.threshold(2, 1), math.inf)
        self.assertEqual(ch.threshold(2, 0), 1)
        self.assertAlmostEqual(ch.threshold(2, -3), .4)

    def test_released_model_arithmetic(self):
        with ch.OUTPUT.open() as file:
            rows = [{k: float(v) for k, v in r.items()} for r in csv.DictReader(file)]
        self.assertEqual([r['length_um'] for r in rows], list(ch.q.LENGTHS))
        for row in rows:
            self.assertAlmostEqual(row['reported_label'], 1/row['floor_B']-1/row['floor_A'], places=9)
            for name in ('reported', 'rounded_positive', 'rounded_all'):
                fixed, common, separate, frac = (row[name+'_'+s] for s in
                                                 ('label','shared','separate','tie_fraction'))
                self.assertLessEqual(common, fixed)
                self.assertLessEqual(separate, common)
                self.assertLess(separate, 0)
                if frac:
                    self.assertAlmostEqual((1-frac)*common+frac*separate, 0, places=10)
                else:
                    self.assertLessEqual(common, 0)
            for key in ('label', 'shared', 'separate'):
                self.assertLessEqual(row['rounded_all_'+key], row['rounded_positive_'+key])
                self.assertLessEqual(row['rounded_positive_'+key], row['reported_'+key])


if __name__ == '__main__':
    unittest.main()
