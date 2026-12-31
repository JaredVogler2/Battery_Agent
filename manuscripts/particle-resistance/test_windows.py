"""Exact controls for changed endpoints, uncertainty and alternative fits."""
from fractions import Fraction as Q
import json
from math import prod
import unittest

import windows as w


def case(name):
    entry, = (r for r in w.cases() if r[0]['name'] == name)
    return entry


class Windows(unittest.TestCase):
    def test_shared_frequency(self):
        # The weak-arm constraint at .01 and the .01 endpoint share a pole.
        optical = {Q(f) for f in ('.01', '.02', '.08', '.2', '.8')}
        t = Q(13, 51)
        for low, degree in [(Q('.01'), 12), (Q('.05'), 14)]:
            b, s = w.setup(low, Q('.05'))
            denominator = prod(t*t + f*f for f in optical | {low, Q(10)})
            self.assertEqual(s.N, degree)
            self.assertEqual(len(b.DEN), degree + 1)
            self.assertEqual(s.denominator(t), denominator)
            self.assertEqual(sum(v*t**i for i, v in enumerate(b.DEN)), denominator)

    def test_witness_and_wrong_window(self):
        row, low, err, d, bound, upper = case('L50_e50')
        _, s = w.setup(low, err)
        x, gx, gy, a, m, t, n = (Q(row[k]) for k in
                                  ('RX', 'gX', 'gY', 'rate1', 'mass1', 'rate2', 'mass2'))

        def run(f, gain):
            return w.evaluate(s.amplitudes(), f, err, 20, x, gain, gy, [(a, m), (t, n)])

        p, ratio = run(low, gx)
        self.assertTrue(bound < p < upper and ratio < d)
        self.assertGreater(run(Q('.01'), gx)[1], d)
        with self.assertRaises(ValueError):
            run(low, gx*Q(10001, 10000))

    def check_leaf(self, name, *, bad_mass=False, meter=False):
        _, low, err, d, bound, _ = case(name)
        b, s = w.setup(low, err)
        leaf = json.loads((w.BANK/(name+'.json')).read_text())['tree']
        box = b.ROOT
        while isinstance(leaf, list):
            axis, leaf, _ = leaf
            box = next(b.children(box, axis))
        args = (d, bound, 'absolute')
        data = s.amplitudes()
        b.leaf(leaf, box, *args)
        s.check_leaf(box, leaf, data, *args)
        if bad_mass:
            # A positive but excessive multiplier fails the blocking constraint.
            leaf = {**leaf, 'mass': '1'}
        if meter:
            args = (case('L50_e50_meter')[3], bound, 'absolute')
            self.assertEqual(args[0]*Q(98, 102), 4)
        with self.assertRaises(ValueError):
            b.leaf(leaf, box, *args)
        with self.assertRaises(ValueError):
            s.check_leaf(box, leaf, data, *args)

    def test_corrupt_multiplier(self):
        self.check_leaf('L10_e50', bad_mass=True)

    def test_cannot_reuse_exact_leaf_with_meter_error(self):
        self.check_leaf('L50_e50', meter=True)

    def test_outside_window_factors(self):
        _, low, err, d, bound, _ = case('L50_e50')
        b, _ = w.setup(low, err)
        self.assertEqual(b.read(w.BANK/'L50_e50.json')[:3], (d, bound, 'absolute'))
        # J(L)/J(0+) times J(infinity)/J(10) equals P/d_actual.
        self.assertEqual(bound/d, Q('345.9275'))
        self.assertGreater(bound/d, Q('18.59')**2)
        self.assertLess(bound/d, Q('18.60')**2)


if __name__ == '__main__':
    unittest.main()
