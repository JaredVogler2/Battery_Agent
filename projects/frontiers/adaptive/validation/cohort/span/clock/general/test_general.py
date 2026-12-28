"""Independent stop, interval and origin checks. No optimizations or network."""
from fractions import Fraction as F
import unittest

import certificate as m
from chain import old_data


def line(y0, y1):
    return lambda y: y0+(y1-y0)*y


def reverse(u, parts):
    """Work backward using the physical endpoints of the allowed lead box."""
    if not parts:
        return u-m.d
    # l(y) is the low needed by the suffix to handle the high y.
    l = line(*(reverse(F(z), parts[1:]) for z in (0, 1)))
    for _ in range(parts[0]):
        # Upper pair l(u),u forces at least this lead by a slow, late stop.
        lead = l(u)+m.j-(1-m.A)*(u-m.D)
        # Lower pair l(t),t forces no more than t-j-(1-B)*(l(t)+D).
        u = (lead+m.j+(1-m.B)*(l(0)+m.D))/(1-(1-m.B)*(l(1)-l(0)))
    return l(u)


class Span(unittest.TestCase):
    def test_simultaneous_cover(self):
        v, w = reverse(m.b, (2, 2)), reverse(m.b, (1, 2))
        self.assertEqual(v, m.G42.inverse(m.b))
        self.assertEqual(w, m.H[3].inverse(m.b))
        for parts in ((3, 1), (4,), (1, 3)):
            self.assertGreater(reverse(m.b, parts), v)
        for parts in ((2, 1), (3,), (1, 1)):
            self.assertGreater(reverse(m.b, parts), w)
        right = reverse(w+1, (1,))-reverse(w, (1,))
        u = (w-reverse(0, (1,)))/right
        self.assertEqual(u, m.FULL[1](w))
        # Independent evaluation of the binding history and its time.
        x = m.Y(reverse(m.b, (1, 1, 2)), m.b)
        t0 = reverse(0, (1, 1, 1))
        slope = reverse(1, (1, 1, 1))-t0
        upper = (x+m.j+(1-m.B)*(m.D+t0))/(1-(1-m.B)*slope)
        gate_low = t0+slope*upper
        result = 120*(m.B*(gate_low+2*v+3*m.D)+3*m.rho+m.Y(w, u)-x)
        self.assertEqual(result, m.lower())

    def test_extra_delay_with_physical_stops(self):
        # Independently intersect the feasible end offsets of two worlds.
        # Impose the narrowest possible upper curve U+s before the target.
        past = list(old_data())
        checked = 0
        for n in (2, 3, 4):
            g = m.FULL[n-2]
            for c in (m.BOTTOM, F('.72'), m.H[n].inverse(m.b)):
                u = m.H[n](c)
                z, cap = m.high(g, u), m.FULL[n-1].at_X()(c)
                for p in (z, (z+cap)/2, cap):
                    top = g.at_X().inverse(p)
                    if n == 2 and p == z:
                        continue
                    # Use strict interior pairs, with room at both ends.
                    r = top-F(1, 10**7)
                    err = F(1, 10**8)
                    self.assertGreater(m.Y(r, g(r)+err), m.X(c, g(c)+err))
                    for w in (c, r):
                        y = g(w)+err
                        self.assertLess(m.X(w, y), p)
                        self.assertLess(y, u)
                        worlds = [(w, w), (w+m.D, y)]  # charge, target
                        lo = max(max(q-u, -p-m.j+m.B*q) for q, _ in worlds)
                        hi = min(min(q-t, -p+m.j+m.A*q) for q, t in worlds)
                        self.assertLessEqual(lo, hi)
                        delay = hi+p+m.j+m.rho
                        self.assertEqual(delay, m.latest_delay(p, w, y))
                        if n >= 3:
                            self.assertGreater(delay, m.E(c)+m.EXTRA[n])
                        for q, target in worlds:
                            # Recover an admissible actual start and current.
                            alpha = max(m.B, (hi+p-m.j)/q)
                            jitter = hi+p-alpha*q
                            self.assertLessEqual(alpha, m.A)
                            self.assertLessEqual(abs(jitter), m.j)
                            self.assertEqual((hi+p-jitter)/alpha, q)
                            self.assertEqual(abs(q-(w+m.D/2)), F('.01'))
                            self.assertTrue(0 <= target-q <= -hi)
                            # A demand slope >1 guarantees this is first stop.
                            self.assertGreater(1/alpha, 1)
                            for offset, val in ((hi, q), (0, target)):
                                time = m.K+offset
                                for t, rate, low, high in past:
                                    self.assertLessEqual(low, val+max(0, t+rate*low-time))
                                    self.assertLessEqual(val, high+max(0, time-t-rate*high))
                        checked += 1
        self.assertEqual(checked, 48)

    def test_endpoint_certificates(self):
        ans = m.lower()
        self.assertTrue(F('220.2430534331') < ans < F('220.2430534332'))
        self.assertEqual(len(list(m.rows())), 8)
        points = (F(0), m.P0, m.P1, m.P2, m.FIRST_MAX)
        for k, (left, right) in enumerate(zip(points, points[1:])):
            l, r = m.prices(k, left), m.prices(k, right)
            for a in (F(1, 10), F(1, 2), F(9, 10)):
                mid = m.prices(k, left+a*(right-left))
                for key in mid:
                    self.assertEqual(mid[key], l[key]+a*(r[key]-l[key]))
        for n in (2, 3, 4):
            m.endpoint(n, (m.BOTTOM+m.H[n].inverse(m.b))/2)


if __name__ == '__main__':
    unittest.main()
