"""Independent scalar, geometric and sign checks for M03 and M04."""
from fractions import Fraction as Q
from itertools import product
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
import sodium_loading as s


class LoadingTests(unittest.TestCase):
    def test_molar_budget(self):
        self.assertEqual(s.HOST, Q('97.87495922'))
        self.assertAlmostEqual(float(s.BUDGET), 87.62684587, places=7)
        for both, count, area in product((0, 1), (0, 1), (Q('0.4'), Q('0.6'), Q(1))):
            row = s.budget(count, both, area)
            # Work on a 1 cm² original cathode, masses in mg and charge in µAh.
            hc = Q('0.5')*area
            mass = 1+both*hc
            apparent = 125*(mass+count*s.ADDED)
            self.assertEqual(row['modified_mAh_g_HC']*hc, apparent)
            self.assertEqual(row['gain_mAh_g_host'], apparent-61*mass)
            x = row['minimum_Na_per_formula']
            self.assertEqual(125*(mass*s.HOST+count*x*s.NA)-61*mass*s.HOST, x*s.F)
            self.assertEqual(x <= Q('.32'), row['within_budget'])
        self.assertEqual([s.budget(c, 1, Q('.6'))['within_budget'] for c in (0, 1)],
                         [True, False])
        with self.assertRaises(ValueError):
            s.budget(1, 1, area=0)

    def test_thresholds_and_rounding(self):
        for r in s.limits():
            h = r['max_HC_per_host']
            tol = r['min_opposing_loading_change']
            self.assertEqual(Q('.5')*(1-tol)/(1+tol), h)
            flag = r['count_added_Na']
            if r['inputs'] == 'nominal':
                self.assertEqual(s.budget(flag, 1, 2*h)['excess_mAh_g_host'], 0)
                self.assertFalse(s.budget(flag, 1, 2*h+Q(1, 10**8))['within_budget'])
                self.assertEqual(s.budget(flag, 1, hc=1-tol, oxide=2*(1+tol))
                                 ['gain_mAh_g_host'], s.BUDGET)
            else:
                corners = product((Q('60.5'), Q('61.5')), (Q('124.5'), Q('125.5')),
                                  (Q('.315'), Q('.325')))
                self.assertEqual(h, max(s.max_h(flag, *z) for z in corners))
                self.assertLess(h, Q('.5'))

    def test_geometry(self):
        p = {row['trace']:row['estimated_mAh_g'] for row in s.profiles()}
        self.assertEqual(len(p), 10)
        self.assertLess(abs(p['S6_second_down']-60), 1)
        self.assertLess(abs(p['S7_fresh_charge']-206), 1)
        self.assertLess(abs(p['S1_to_1.5V']-p['S5b_initial_predischarge']), Q('.1'))
        self.assertGreater(p['S5b_initial_charge'], 200)
        # Synthetic split strokes, tick and legend. No PDF dependency.
        ops = [([10, 0], b'm'), ([10, 69], b'l'), ([], b'S'),
               ([1, 2], b'm'), ([3, 2], b'l'), ([], b'S')]
        for start in (0, 12):
            ops += [([i, 0], b'l' if i > start else b'm') for i in range(start, start+13)]
            ops.append(([], b'S'))
        self.assertEqual(s.drawings(ops), ((10,), [(0, 24)]))
        with self.assertRaises(ValueError):
            s.replay(Path(__file__))

    def test_charge_extrema(self):
        a, b, c = (Q(50*i, 673) for i in [1652, 2763, 1178])
        for row in s.balance():
            m = 1+s.ADDED*row['count_added_Na_on_S5b_charge']
            ref = row['reference']
            w = m if ref == 'S5b_per_added_mass_inclusive' else 1
            corners = [(b+y)*m-(a+x)-(s.BUDGET if ref == 'stoichiometric' else (c+z)*w)
                       for x, y, z in product([-2, 2], repeat=3)]
            self.assertEqual(min(corners), row['low_at_2'])
            self.assertEqual(max(corners), row['high_at_2'])

    def test_replay_tables(self):
        s.check()


if __name__ == '__main__':
    unittest.main()
