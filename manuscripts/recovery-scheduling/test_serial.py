"""Numerical controls for the whole-second result, including a separate solver."""
from fractions import Fraction as Q
import unittest

import serial as s


def independent(u, n):
    """Work in mAh. Enumerate terminal lead changes, then scan backwards.

    No step coalescing, envelope deques, symbolic perturbations or calls
    to the main solver. At each upper edge keep every earlier constraint
    until a common whole-second command becomes impossible.
    """
    low = Q(3809773, 8500)
    high = Q('968.788')
    d = 100-2*u
    fast, slow = Q(3600, 1)/Q('686.8'), Q(3600, 1)/Q('673.2')
    scale = Q('7.2')
    k = int(slow*low + 60 - (scale-slow)*(d-20))+1
    edge = low+d
    bounds = []
    child = []
    while edge < high:
        bounds.append(edge)
        child.append(max(low, (k+60+(scale-fast)*20-scale*d)/fast))
        edge = (k+scale*d-60-(scale-slow)*20)/slow
        k += 1
    for _ in range(n-1):
        pairs = []
        for y, z in zip(bounds, child):
            p = scale*z + 60 - (scale-slow)*(y-20)
            q = scale*y - 60 - (scale-fast)*(z+20)
            pairs.append((-((-p.numerator)//p.denominator), int(q)))
        parent = []
        for j in range(len(child)):
            first, last = 1, 19740
            z = low
            for i in range(j, -1, -1):
                if child[i] <= low:
                    break
                l, h = pairs[i]
                if first < l:
                    first = l
                if last > h:
                    last = h
                if first > last:
                    z = child[i]
                    break
            parent.append(z)
        child = parent
    return child[-1]-low


class Frontier(unittest.TestCase):
    def test_direct_recurrence(self):
        for n in (2, 3, 4, 5, 6):
            with self.subTest(n=n):
                self.assertEqual(independent(s.LIMITS[n], n), 0)

    def test_finite_perturbation(self):
        # Check actual neighboring points independently of the tie convention.
        for n in (2, 3, 4, 5):
            with self.subTest(n=n):
                u = s.LIMITS[n]+Q(1, 10**10)
                excess = independent(u, n)
                self.assertGreater(excess, 0)
                self.assertEqual(excess, (s.outcomes(u, n)[1][-1]-s.LOW)/s.UNIT)

    def test_reference_design(self):
        count, req = s.outcomes('32')
        self.assertEqual(count, 50)
        self.assertGreater(req[3], s.LOW)
        self.assertEqual(req[4], s.LOW)
        self.assertEqual(independent(Q(32), 5), 0)

    def test_first_layer(self):
        for n, u in s.LIMITS.items():
            d = s.goal(u)
            for r in s.terminal(d):
                self.assertLess(r.lead-1, s.left(r.hi-d, r.hi))
                self.assertGreaterEqual(r.lead, s.left(r.hi-d, r.hi))
                self.assertLessEqual(r.lead, s.right(r.required, r.required+d))
            if n == 2:
                self.assertEqual(s.left(s.HIGH-d, s.HIGH), 4585)

    def test_unlimited_gap(self):
        v, y = s.gap_pair()
        self.assertEqual((y-v)/s.UNIT+2*s.LIMITS[6], 100)
        self.assertEqual((s.left(v, y), s.right(v, y)), (5042, 5043))
        with self.assertRaises(ValueError):
            list(s.terminal(s.goal(s.LIMITS[6]+Q(1, 10**10))))

    def test_resolution_and_domains(self):
        for u, count in [('31.97', 49), ('32.03', 51), ('32.20', 54), ('33.15', 94)]:
            self.assertEqual(len(list(s.common(s.goal(u)))), count)
        with self.assertRaises(ValueError):
            s.goal(40)


if __name__ == '__main__':
    unittest.main()
