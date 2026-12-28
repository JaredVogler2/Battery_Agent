"""Independent witness replay and failure-mode checks for sturm.py."""
from csv import DictReader
from fractions import Fraction as Q
from math import sqrt
import unittest

import sturm as s


def replay(row, values):
    x, gx, gy = (Q(row[k]) for k in ('RX', 'enhanced_gain', 'weak_gain'))
    modes = [(Q(0), Q(1))]+[(Q(row[k+'_rate']), Q(row[k+'_mass']))
                              for k in ('slow', 'fast')]
    s.require(min(x, gx, gy, *(a for pair in modes[1:] for a in pair)) > 0,
              'nonpositive component')

    def j(f):
        return sum(m/(1+(t/f)**2) for t, m in modes)

    slack = []
    for (arm, f), datum in values.items():
        r, gain = (x, gx) if arm == 'X' else (20*x, gy)
        # |R + sum m/(t+if)|^2 via pairwise scalar products.
        square = r*r+sum(2*r*m*t/(t*t+f*f) for t, m in modes)
        square += sum(m*n*(t*u+f*f)/((t*t+f*f)*(u*u+f*f))
                      for t, m in modes for u, n in modes)
        amp2 = gain**2/(f**2*square)
        s.require(max(0, datum-s.E)**2 < amp2 < (datum+s.E)**2, 'optical fit')
        slack.append((float(s.E)-abs(sqrt(float(amp2))-float(datum)), arm, f))
    p = sum(m for t, m in modes)
    cap, actual = Q(row['d']), j(s.H)/j(s.L)
    s.require(1 < actual < cap, 'electrical fit')
    return cap, p, p/j(s.L), cap-actual, min(slack)


class Tests(unittest.TestCase):
    def test_tangent_and_crossing(self):
        # Two unseen roots between adjacent integer interpolation samples,
        # plus an isolated double root that would not change a sampled sign.
        for c, n in ((Q(0), 1), (Q(1, 10**25), 2), (Q(-1, 10**25), 0)):
            def f(t):
                return (c-(t-Q(1, 257))**2)*(1+t)**12
            values = [f(k) for k in range(15)]
            self.assertLess(max(values), 0)
            self.assertEqual(s.roots(s.interpolate(values)), n)

    def test_directions(self):
        for a, u, b in ((Q(0), Q(1, 2), Q(1)), (Q(3, 8), Q(3, 8), Q(7, 16))):
            pa, pu, pb = map(s.direction, (a, u, b))
            self.assertGreaterEqual(s.cross(pa, pu), 0)
            self.assertGreaterEqual(s.cross(pu, pb), 0)
            sec = (s.cross(pu, pb)+s.cross(pa, pu))/s.cross(pa, pb)
            self.assertEqual(sec-1, 2*(u-a)*(b-u)/((1+u*u)*(1+a*b)))

    def test_reject_invalid(self):
        box = [(Q(0), Q(1))]*4
        for prices in ({'ratio': '1'}, {'mass': '1'}, {'ratio': '-1'}):
            with self.assertRaises(ValueError):
                s.check_leaf(box, prices, s.amplitudes(), Q(4), Q(1519), 'absolute')

    def test_witnesses(self):
        for row in DictReader((s.HERE.parent/'examples.csv').read_text().splitlines()):
            d, p, norm, gap, slack = replay(row, s.amplitudes())
            print(f'd={d}  P={float(p):.10f}  P/J(L)={float(norm):.10f}  '
                  f'd-ratio={float(gap):.4e}  smallest amplitude slack '
                  f'{slack[0]:.4e} ({slack[1]}, {slack[2]} Hz)')
            # Perturb the high rate to deliberately spoil a near-boundary fit.
            row['fast_rate'] = str(Q(row['fast_rate'])*Q(99, 100))
            with self.assertRaises(ValueError):
                replay(row, s.amplitudes())


if __name__ == '__main__':
    unittest.main()
