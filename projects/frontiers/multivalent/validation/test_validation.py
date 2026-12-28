"""Offline checks. F18_SOURCE=1 adds byte-pinned primary source replay."""

import csv
from itertools import product
import os
from pathlib import Path
import sys
import unittest

import numpy as np
from scipy.optimize import linprog

sys.path.insert(0, str(Path(__file__).resolve().parent))
import balance as b
import pulse


class Validation(unittest.TestCase):
    def test_figure_data(self):
        from figure import figure
        from xml.etree import ElementTree
        svg = figure()
        ElementTree.fromstring(svg)
        self.assertEqual(svg, (b.ROOT/'charge.svg').read_text())

    def test_reproducible_tables(self):
        for filename, rows in b.tables().items():
            if filename != 'carriers.csv':
                self.assertEqual((b.ROOT/filename).read_text(), b.render(rows), filename)

    def test_figure_branches(self):
        # A second reading of the same plot using curve extrema, not dots.
        self.assertAlmostEqual(b.branches(True)['3-4'], b.branches()['3-4'], places=4)
        self.assertAlmostEqual(b.branches()['3-4']/24, 10.22241, places=4)
        self.assertAlmostEqual(b.branches()['0-3']/5, 106.0021, places=3)
        self.assertAlmostEqual(b.Q1, 239.327, places=3)
        rows = list(b.chloride_balance())
        self.assertEqual([row['within_ten_percent'] for row in rows[-3:]], [False,False,True])
        self.assertAlmostEqual(rows[-1]['assay_mAh_g'], b.Q1*(2*.86-1/1.1+.14/.8))
        self.assertLess(rows[2]['assay_mAh_g'], .6*rows[2]['electrical_mAh_g'])
        self.assertLess(list(b.yoo_sensitivity())[-1]['max_mAh_g'], .9*b.branches()['0-3'])

    def test_carrier_solution_records(self):
        # Verify every stored witness in original (unscaled) formula units.
        # LP solvers can choose different but equivalent vertices.
        with (b.ROOT/'carriers.csv').open() as f:
            saved = list(csv.DictReader(f))
        for row, computed in zip(saved, b.intervals(), strict=True):
            for k in ('scenario', 'residual', 'feasible', 'bound'):
                self.assertEqual(row[k], str(computed[k]))
            if row['feasible'] != 'True':
                continue
            val = float(row['MgCl_charge_fraction'])
            self.assertAlmostEqual(val, computed['MgCl_charge_fraction'], places=6)
            data = []
            eps = 1.e-6
            for j, end in ((3, 'D'), (4, 'C')):
                x,y,a,p,s = [float(row[f'{end}_{k}_per_Ti'])
                             for k in ('Mg2','MgCl','APC','PYCl','MgCl2')]
                self.assertGreaterEqual(min(x,y,a,p,s), -eps)
                if row['residual'] == 'MgCl2':
                    self.assertLess(a+p, eps)
                if row['residual'] in ('stock','APC_PY'):
                    self.assertLess(s, eps)
                if row['residual'] == 'no_PY_salt':
                    self.assertLess(p, eps)
                if row['residual'] == 'stock':
                    self.assertLess(abs(.8*a-p), eps)
                if j == 3 and row['max_residual_Mg_D_Ti']:
                    self.assertLess(2*a+s, float(row['max_residual_Mg_D_Ti'])+eps)
                mg = x+y+2*a+s
                cl = y+5*a+p+2*s
                self.assertLess(abs(mg/b.DATA[f'Y{j}_Mg_per_Ti']-1), float(row['Mg_rel'])+eps)
                self.assertLess(abs(mg/cl/b.DATA[f'Y{j}_Mg_per_Cl']-1),
                                float(row['MgCl_ratio_rel'])+eps)
                data.append((x,y))
            dx,dy = np.subtract(*data)
            self.assertGreaterEqual(min(dx,dy), -eps)
            q = 2*dx+dy
            self.assertLess(abs(q*b.Q1/b.branches()['3-4']-1), float(row['e_rel'])+eps)
            self.assertLess(abs(dy/q-val), eps)

    def test_closed_form_and_observational_equivalence(self):
        e = b.branches()['3-4']/b.Q1
        # Fixed stock forces Cl = y + 5.8 a and Mg = x + y + 2 a.
        da = (e - 2*.86 + 1/1.1 - .14/.8)/1.8
        exact = (1/1.1 - .14/.8 - 5.8*da)/e
        for k, _ in b.carrier_bounds('stock'):
            self.assertAlmostEqual(k, exact)
        low, high = b.carrier_bounds('free')
        self.assertAlmostEqual(low[0], 0.)
        self.assertGreater(high[0], .84)
        self.assertEqual(b.carrier_bounds('MgCl2'), [])
        # Without organic chloride carryover all the apparent charge gap
        # must be met by extra APC, two Mg per complex on the D coupon.
        self.assertGreater(2*da*1.8, .04/.9+.01)
        self.assertEqual(b.carrier_bounds('no_PY_salt', cap_d=.04/.9+.01), [])
        # Distinct charged carriers yield the same Mg, Cl, electrons.
        # For u chlorides, u MgCl+ can be replaced by u/3 Mg2Cl3+ and u/3 Mg2+.
        np.testing.assert_allclose(np.array([1,1,1]),
                                   (np.array([2,3,1])+np.array([1,0,2]))/3.)

    def test_fixed_organic_and_aluminum(self):
        a,b1,c,d = list(b.identical_totals())
        for u,v in ((a,c),(b1,d)):
            for k in ('APC','PYCl','total_Mg','total_Cl','stored_e'):
                self.assertAlmostEqual(u[k],v[k])
            self.assertGreaterEqual(min(u['Mg2'],u['MgCl'],u['MgCl2']),0.)
            self.assertGreaterEqual(min(v['Mg2'],v['MgCl'],v['MgCl2']),0.)
        self.assertAlmostEqual(a['stored_e']-b1['stored_e'],a['branch_e'])
        self.assertEqual(a['MgCl_fraction'],0.)
        self.assertGreater(c['MgCl_fraction'],.75)
        self.assertLess(2*c['APC']+c['MgCl2'],.04/.9+.01)
        self.assertGreater(2*a['APC']+a['MgCl2'],.40)

    def test_pulse_lower_bound_sharp(self):
        low, high = b.carrier_bounds('free', .02, .05, .01, .04/.9+.01)
        direct = list(b.tracer_scenarios())[1]['excess_lower']
        self.assertAlmostEqual(low[0], direct)
        self.assertGreater(direct, .5)
        self.assertLess(high[0], .92)
        without = b.carrier_bounds('free', .02,.05,.01)
        self.assertAlmostEqual(without[0][0], 0.)
        self.assertAlmostEqual(without[1][0], high[0])
        # A central model with true MgCl+ reversible fraction zero has
        # enough residual Mg to spoof the test if the hidden cap is wrong.
        _, a = b.carrier_bounds('free')[0]
        self.assertGreater(2*a[2]+a[4]-.04/.9, .33)

    def test_isotope_endpoints(self):
        # Direct enumeration over all simultaneous errors, including the
        # shared discharge-metal factor in carryover and total amount.
        vals = []
        for signs in product((-1.,1.), repeat=6):
            d,c,m,z,w,e = np.array([1., .14, .128, .1, .9, 1.02512]) + (
                np.array([.02,.14*.02,.001,.001,.001,.01*1.02512])*signs)
            carry = d*(m-z)/(w-z)/.9
            vals.append(2*(d-c-carry-.01)/e-1)
        results = list(pulse.read_examples(b.ROOT/'simulated_inputs.csv'))
        self.assertAlmostEqual(min(vals), results[0]['min_statistic'])
        self.assertEqual([r['above_threshold'] for r in results],
                         [True, False, False, False, True, False, True])
        for r in (float('nan'), 0, 1.2):
            with self.assertRaises(ValueError):
                pulse.evaluate('bad','return',1,.2,.1,1,.01,.1,.9,.16,.001,r,0,.25)

    def test_salt_stress_independent_lp(self):
        # Original variables at charged state consist of true stored Mg, Li,
        # retained Mg salt and retained Li salt. Allow true Li to remain too.
        for row in b.salt_stress():
            r = row['Mg_per_Li_max']
            h = row['abs_error_per_Ti']
            scale = row['endpoint_scale_rel']
            m, l = .17-h, .01+h
            if r == 'unbounded':
                r = 100
            sol = linprog([2,1,0,0], A_ub=[[0,0,1,-r]], b_ub=[0],
                          A_eq=[[1,0,1,0],[0,1,0,1]], b_eq=[m,l], method='highs')
            self.assertTrue(sol.success)
            maximum = (.83+3*h)*(1+scale) - sol.fun*(1-scale)
            self.assertAlmostEqual(maximum, row['max_electrons_per_Ti'])

    def test_material_controls(self):
        z = list(b.zirconium())
        self.assertEqual([r['two_per_Mg_within_ten_percent'] for r in z], [False]*2+[True]*4)
        self.assertAlmostEqual(z[-2]['charge_e'], 1.22)
        self.assertAlmostEqual(z[-2]['Mg_per_formula'], .65)
        self.assertAlmostEqual(z[-1]['Mg_per_formula'], .66)
        self.assertLess(list(b.calcium())[-1]['rounding_high'], .477)
        self.assertAlmostEqual(list(b.calcium())[-1]['ppm_x_difference'], .4616204)
        for r in b.qu_bench():
            if r['model']=='intact' and r['relative_error']==0:
                self.assertGreater(r['Mg_fraction_outside'], .90)
        self.assertAlmostEqual(list(b.roy_bench())[0]['gap_mAh_g'], 91.12318, places=4)

    def test_host_limits(self):
        for row in b.reservoir():
            if row['oxide'] == '2mg_beta':
                self.assertLess(row['host_need_umol'], row['supply_umol'])
            if row['oxide'].startswith('conditioned') and row['x_end'] < 1:
                self.assertAlmostEqual(row['uL_for_20pct_reserve'], 66.25)
            if row['oxide']=='7mg_beta' and row['x_end']==2:
                self.assertEqual(row['reserve_at_host_limit']<0, row['accessible_uL']==600)

    @unittest.skipUnless(os.getenv('F18_SOURCE') == '1', 'set F18_SOURCE=1 to download nine PDFs')
    def test_sources(self):
        from extract import replay
        self.assertEqual(replay(), len(b.DATA))


if __name__ == '__main__':
    unittest.main()
