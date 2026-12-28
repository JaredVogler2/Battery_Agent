"""Direct checks of angular envelopes, multipliers, proof data and examples."""
from fractions import Fraction as Q
from itertools import product
from math import prod
import unittest

import envelope as e


class Envelope(unittest.TestCase):
    def test_full(self):
        e.main()

    def test_arc(self):
        # Interpolate the endpoints of the arc on the unit circle and
        # verify the exact secant error. Works at zero and pi/2 too.
        for a, b in ((Q(0), Q(1)), (Q(1, 10), Q(3, 5)), (Q(1, 9), Q(1, 8))):
            for k in range(9):
                t = a+(b-a)*k/8
                x, y = (1-t*t)/(1+t*t), 2*t/(1+t*t)
                self.assertEqual(x*x+y*y, 1)
                self.assertGreaterEqual(y*(1-a*a), 2*a*x)
                self.assertGreaterEqual(2*b*x, y*(1-b*b))
                z = ((1-a*b)*x+(a+b)*y)/(1+a*b)
                self.assertEqual(z-1, 2*(t-a)*(b-t)/((1+t*t)*(1+a*b)))
                self.assertGreaterEqual(z, 1)

    def test_linear_forms(self):
        # Directly build the unexpanded transfer, including the series
        # terms. Use both the blocking atom and nonzero rates.
        box = tuple((Q(1, 8), Q(3, 4)) for _ in e.OBS)
        r, extra = Q(27, 10), Q(17, 1000)
        d, P = Q(4), Q('1519.469')
        def phi(f, t):
            return f*f/(t*t+f*f)
        def xy(f, t, arm):
            return phi(f, t), f*t/(t*t+f*f)+f*(r if not arm else 20*r+extra)
        for mode, t in product(('absolute', 'normalized'), (Q(0), Q('.0002'), Q('.2'), Q(334))):
            def direct(z):
                p = e.numerator(z)
                numer = sum(v*t**i for i, v in enumerate(p))
                return (numer/prod(t*t+f*f for f in e.FREQS)+z[-3]*(t == 0)
                        +z[-2]*r+z[-1]*extra)
            def evaluate(k):
                return direct(e.vector(k, box, d, P, mode))
            self.assertEqual(evaluate('ratio'), d*phi(e.L, t)-phi(e.H, t))
            unit = int(t == 0) if mode == 'absolute' else phi(e.L, t)
            self.assertEqual(evaluate('mass'), P*unit-1)
            for i, (arm, k) in enumerate(e.OBS):
                f, a0, b0 = e.DATA[k]
                a, b = box[i]
                x, y = xy(f, t, arm)
                self.assertEqual(evaluate(f'{i}/lower'), y*(1-a*a)-2*a*x)
                self.assertEqual(evaluate(f'{i}/upper'), 2*b*x-(1-b*b)*y)
                rx, ry = xy(Q('.02'), t, arm)
                c = Q(7, 13)
                h = (b0 if arm else a0)+Q('.05')
                l = e.DATA[1][arm+1]-Q('.05')
                self.assertEqual(evaluate(f'{i}/7/13'),
                                 ((1-a*b)*x+(a+b)*y)/(1+a*b)
                                 -l/h*(rx*(1-c*c)+ry*2*c)/(1+c*c))

    def test_reject_bad_certificates(self):
        for p in ([Q(0)], [Q(-1), Q(2), Q(-1)], [Q(-1), Q(4), Q(-2)]):
            with self.assertRaises(ValueError):
                e.sign_test(p)
        self.assertGreater(e.sign_test([Q(-1), Q(1), Q(-1)]), 1)
        for root in ({}, {'mass':'1'}, {'ratio':'-1'}, [0, {}], [4, {}, {}]):
            with self.assertRaises(ValueError):
                e.verify(root, Q(4), Q(1519), 'absolute')
        bad = next(e.DictReader((e.HERE/'examples.csv').read_text().splitlines()))
        bad['weak_gain'] = '1'
        with self.assertRaises(ValueError):
            e.witness(bad)

    def test_witness_margins(self):
        x, y, z = e.examples()
        self.assertTrue(Q('1519.469') < x[1] < Q('1519.46944'))
        self.assertTrue(Q('1402.57') < y[1] < Q('1402.571'))
        self.assertTrue(Q('1005.19') < z[1] < Q('1005.201'))
        self.assertTrue(y[-1]*Q(49, 51) < 4)


if __name__ == '__main__':
    unittest.main()
