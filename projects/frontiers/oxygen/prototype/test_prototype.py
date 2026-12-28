"""F14. Independent checks on all profile allocations, chemistry and ledgers."""
import os
from pathlib import Path
import unittest

import numpy as np
from scipy.optimize import linprog
import prototype as p


class AllocationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.curves = p.curves_from_bins()
        cls.means = p.read('means.csv')
        cls.records = p.read('cycling.csv')

    def test_replay(self):
        p.run()
        self.assertEqual(len(self.curves),30)
        self.assertEqual(len(self.records),296)

    def test_voltage(self):
        for c,row in zip(self.curves,self.means):
            v = [b['mean'] for b in c.bins]
            self.assertTrue(all(b['minimum'] <= b['mean'] <= b['maximum'] for b in c.bins))
            self.assertLess(max(np.diff(v)),0)
            self.assertAlmostEqual(c.m,row['discharge'],places=9)
            panel = self.records[c.k-5]['v_Zr']
            self.assertLess(abs(row['median']-panel),.0053)
            self.assertGreater(panel-c.m,.075)
        self.assertAlmostEqual(self.curves[0].m-self.curves[-1].m,.118204,places=6)

    def test_witness_directly(self):
        # Apply the assignment bin by bin, independent of the area routine.
        for c,w in zip(self.curves,p.read('witness.csv')):
            self.assertEqual(c.k,w['cycle'])
            f,t = w['share'],w['mix']
            v = np.array([b['mean'] for b in c.bins])
            z = (1-t)*f + t*np.clip(p.N*f-np.arange(p.N),0,1)
            self.assertTrue(np.all((z >= 0) & (z <= 1)))
            self.assertAlmostEqual(z.mean(),f)
            self.assertAlmostEqual(v@z/z.sum(),3.8343561983,places=8)
            self.assertAlmostEqual(v@(1-z)/(1-z).sum(),3.0752208646,places=8)

    def test_matched_f09_shares(self):
        w = p.read('matched.csv')
        self.assertEqual((w[0]['share'],w[-1]['share']),(.55,.34))
        g = (self.curves[0].m-self.curves[-1].m)/.21
        R = self.curves[0].m+.45*g
        for c,row in zip(self.curves,w):
            f,t = row['share'],row['mix']
            self.assertTrue(0 <= t <= 1)
            self.assertAlmostEqual(t*c.top(f)+(1-t)*f*c.m,f*R,places=8)
            self.assertAlmostEqual((c.m-f*R)/(1-f),R-g,places=8)

    def test_all_scenarios_and_binding_lp(self):
        for row in p.read('bounds.csv'):
            a,g,R = row['assumed_10'],row['g_feasible'],row['R']
            self.assertLessEqual(g,row['g_outer'])
            for c in self.curves:
                f = a+(c.m-self.curves[0].m)/g
                self.assertTrue(0 < f < 1)
                self.assertGreaterEqual(c.top(f)+1e-9,R*f)
                if c.k == row['limiting_cycle']:
                    v = np.array([b['mean'] for b in c.bins])
                    # Maximize assigned energy at the binding cycle and verify
                    # that even the relaxed within-bin envelope fails above g_outer.
                    lp = linprog(-v, A_eq=[np.ones(p.N)], b_eq=[p.N*f],bounds=(0,1))
                    self.assertTrue(lp.success)
                    self.assertAlmostEqual(-lp.fun/p.N,R*f,places=8)
            big = row['g_outer']+1e-6
            target = self.curves[0].m+(1-a)*big
            shares = [a+(c.m-self.curves[0].m)/big for c in self.curves]
            self.assertTrue(any(c.top(f,True)<target*f for c,f in zip(self.curves,shares)))

    def test_stress_and_falsifier(self):
        stress = list(p.stress(self.records))
        self.assertAlmostEqual(stress[4]['CE_shift_pp'],.54415406,places=7)
        self.assertGreater(stress[3]['excess_Zr_minus_LR'],43.)
        self.assertAlmostEqual(stress[4]['excess_Zr_minus_LR'],0.,places=7)
        a,b = self.curves[0],self.curves[-1]
        floor = a.m-b.m-.10*a.gap(.55,outer=True)-.020
        self.assertAlmostEqual(floor,.01696,places=5)

    def test_ledger_and_dose(self):
        expected = [233.1479,770.8736]
        for k,m in enumerate(('LR','Zr')):
            q = np.array([r['q_'+m] for r in self.records])
            ce = np.array([r['ce_'+m] for r in self.records])
            self.assertAlmostEqual((100*q/ce).sum()-q.sum(),expected[k],places=4)
        li,low,high = p.dose()
        self.assertLess(li['wt_percent_of_core'],.162)
        for d in (low,high):
            self.assertAlmostEqual(d['Al_nitrate_nonahydrate_g']/375.13,
                                   d['diammonium_phosphate_g']/132.06)

    @unittest.skipUnless(os.getenv('ZHANG_XLSX'),'set ZHANG_XLSX for source replay')
    def test_source(self):
        p.run(Path(os.environ['ZHANG_XLSX']))


if __name__ == '__main__':
    unittest.main()
