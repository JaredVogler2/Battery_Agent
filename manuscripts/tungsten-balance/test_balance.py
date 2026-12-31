"""Independent checks in mg per mole of Mn-normalized units and mAh per g."""
from fractions import Fraction as Q
from itertools import combinations, product
import unittest

import balance as b


# Order in each candidate formula is Li, W, O, H, C.
MASS = (6940, 183840, 15999, 1008, 12011)
OXIDES = ((2, 0, 1, 0, 0), (0, 1, 3, 0, 0), (2, 1, 4, 0, 0),
          (2, 2, 7, 0, 0), (6, 1, 6, 0, 0))
EXTENDED = OXIDES + ((1, 0, 1, 1, 0), (2, 0, 3, 0, 1))


def mass(formula):
    return sum(n*m for n, m in zip(formula, MASS))


def max_removed(li, w, species):
    """Enumerate basic solutions of the two element balances.

    A maximizing vertex needs at most two species. A single species
    appears as a pair with one of the two amounts equal to zero.
    """
    feasible = []
    for x, y in combinations(species, 2):
        det = x[0]*y[1] - x[1]*y[0]
        if det:
            a = (li*y[1] - w*y[0])/det
            c = (w*x[0] - li*x[1])/det
            if min(a, c) >= 0:
                feasible.append(a*mass(x) + c*mass(y))
    return max(feasible)


def inventory(e, rounding=True, species=EXTENDED, oxygen=0,
              signs=(1, 1, -1, -1, -1, -1)):
    # Table S2. In order, Li and W before, then Li, W, Co and Ni after.
    digits = (1196, 171, 1175, 125, 135, 140)
    units = (1000, 10000, 1000, 10000, 1000, 1000)
    l0, w0, l1, w1, co, ni = (
        (n*(1+sign*e) + sign*Q(int(rounding), 2))/unit
        for n, unit, sign in zip(digits, units, signs))
    if l0 < l1 or w0 < w1:
        return None
    retained = 540*Q(54938, 1000) + co*58933 + ni*58693 + l1*6940 + w1*183840 + oxygen*15999
    return retained, max_removed(l0-l1, w0-w1, species)


def margin(e, scale=0):
    # Cross-multiply the total charge comparison at the favorable ±5 px corners.
    retained, removed = inventory(e)
    return 3390*(1-scale)*retained - 3150*(1+scale)*(retained+removed)


class Balance(unittest.TestCase):
    def test_graph_corners(self):
        # S16 endpoints 273.5 and 295.5 on the shared 121 to 406 axis.
        for dx in (0, 3, 5, Q(21, 2)):
            a, z = b.endpoints(dx)
            self.assertEqual((19*a, 19*z), (3050+20*dx, 3490-20*dx))
            for scale in (Q(0), Q('0.01'), Q('0.05')):
                readings = [(305+2*i*dx)*(1+k*scale)/((349+2*j*dx)*(1+h*scale))
                            for i, j, k, h in product((-1, 1), repeat=4)]
                self.assertEqual(b.required(dx, scale), max(0, 1-max(readings)))
        self.assertEqual(b.required(0), Q(44, 349))
        self.assertEqual(b.required(5), Q(8, 113))

    def test_initial_salt_mass_and_capacity(self):
        pre = Q(1196*6940 + 540*54938 + 136*58933 + 142*58693, 1000) + Q(171*183840, 10000)
        salt = Q(46, 10000)*mass((2, 1, 4, 0, 0))
        self.assertEqual(salt, Q('1203.8936'))
        for label, dx, a, z, need, limit, gain, tie in list(b.summary())[1:]:
            if label.startswith('salt_'):
                initial = pre if label == 'salt_cations_only' else pre+31998
                self.assertEqual(limit, 100*salt/initial)
                self.assertEqual(gain*initial, z*(initial-salt)-a*initial)
                self.assertGreater(need, limit)
                self.assertEqual(z*(initial-salt)*(100-tie), a*initial*(100+tie))

    def test_feed_mass(self):
        # (NH4)10 H2 (W2O7)6 without extra water. Six grams of starting reagent.
        apt = 10*(14007+4*1008) + 2*1008 + 6*(2*183840+7*15999)
        bound = Q(6*12*mass((2, 1, 4, 0, 0)), apt)
        self.assertEqual(bound, 6*12*b.SALT/b.APT)
        self.assertTrue(Q('86.96') < bound/b.required() < Q('86.97'))

    def test_vertices(self):
        for e, rounding, oxygen in product((Q(0), Q('.01'), Q('.05')), (False, True), (0, 2)):
            for species, alpha in ((OXIDES, b.OXIDE), (EXTENDED, b.CARBONATE)):
                retained, removed = inventory(e, rounding, species, oxygen)
                self.assertEqual(b.ceiling(e, rounding, alpha, oxygen), removed/(retained+removed))

    def test_assay_corners(self):
        for e in (Q(0), Q('.02')):
            ratios = []
            for signs in product((-1, 1), repeat=6):
                pair = inventory(e, signs=signs)
                if pair:
                    retained, removed = pair
                    ratios.append(removed/(retained+removed))
            self.assertEqual(max(ratios), b.ceiling(e, True))

    def test_assay_threshold(self):
        t = b.breakpoint()
        self.assertEqual(margin(t), 0)
        self.assertGreater(margin(t-Q('1e-12')), 0)
        self.assertLess(margin(t+Q('1e-12')), 0)
        self.assertTrue(Q('.02467804') < t < Q('.02467805'))

    def test_joint_threshold(self):
        lo, hi = b.breakpoint(True)
        self.assertTrue(Q('.01104673') < lo < hi < Q('.01104674'))
        self.assertLess(hi-lo, Q('1e-25'))
        self.assertGreater(margin(lo, lo), 0)
        self.assertLessEqual(margin(hi, hi), 0)

    def test_scale_and_extra_mass(self):
        points = list(b.frontier())[1:]
        self.assertEqual(len(points), 101)
        for i, (pct, loss, tie, extra, excludes) in enumerate(points):
            e = Q(i, 2000)
            self.assertEqual(pct, e*100)
            retained, removed = inventory(e)
            self.assertEqual(loss, 100*removed/(retained+removed))
            self.assertEqual(excludes, int(margin(e, e) > 0))
            if margin(e) > 0:
                self.assertEqual(margin(e, tie/100), 0)
                # Extra mass is a fraction of the initial total including that mass.
                self.assertEqual(3390*(100-extra)*retained, 3150*100*(retained+removed))
            else:
                self.assertEqual((tie, extra), (0, 0))

    def test_input_domain(self):
        for func, arg in ((b.endpoints, -1), (b.endpoints, 11),
                          (b.ceiling, -1), (b.ceiling, 1)):
            with self.assertRaises(ValueError):
                func(arg)
        for scale in (-1, 1):
            with self.assertRaises(ValueError):
                b.required(5, scale)
        with self.assertRaises(ValueError):
            b.ceiling(oxygen=-1)


if __name__ == '__main__':
    unittest.main()
