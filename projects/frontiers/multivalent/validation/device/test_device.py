"""Offline numerical and logic checks. F18_DEVICE_SOURCE selects optional full replay."""
import os
import random
import unittest
import math
from pathlib import Path

import account
import figure
import integrals
import stock


class Energy(unittest.TestCase):
    def test_branch(self):
        p = [(1.,3.),(2.,2.),(2.,1.),(3.,1.),(5.,0.)]
        z = integrals.integral(p)
        self.assertEqual((z['low'],z['energy'],z['high']), (3.,4.5,6.))
        self.assertEqual(z['mean_V'], 4.5/4)
        self.assertEqual(integrals.split(p+p),[p,p])
        for bad in (p+p, p[:1], [(0,2),(0,3)], [(0,3),(1,math.nan)]):
            with self.assertRaises(ValueError):
                integrals.integral(bad)

    def test_inferred_turns(self):
        v = [2,.42,.41,.44,1,2.11,2.12,1.9,.44,.43,.9]
        p = list(enumerate(v))
        self.assertEqual(integrals.mg_turns(p),([2,9],[6]))
        with self.assertRaises(ValueError):
            integrals.mg_turns(p, high=2.15)

    def test_budget(self):
        self.assertAlmostEqual(account.foil(10,1.55)*stock.CA/1000, 2.073,places=3)
        self.assertAlmostEqual(stock.equivalent(100)*stock.AREA,2.1441,places=4)
        self.assertAlmostEqual(100*account.APC, 8.808,places=3)
        self.assertAlmostEqual(500*account.BORATE, 279.59,places=2)
        x = account.window(3.,300.,.5,200.,.7)
        self.assertAlmostEqual(x['min_load'],3.)
        self.assertAlmostEqual(x['max_load'],3.5)
        self.assertEqual(x['possible'],1)
        self.assertFalse(account.window(3.,200.,.5,200.,.7)['possible'])

    def test_scalar_replay(self):
        account.verify()
        self.assertEqual(figure.svg(),(account.HERE/'device.svg').read_text())
        z = account.measured()
        self.assertLess(abs(z['plot']['image_mean']-z['plot']['reference_mean']),.01)
        self.assertEqual(z['calcium']['count'],20)
        self.assertLess(z['calcium']['last_g'],z['curves']['Ca50_20']['discharge']['capacity']-19)
        m = z['magnesium']
        self.assertTrue(m['duplicate_fast_charge'] and m['duplicate_micro'])
        self.assertLess(m['fast5_restart'],m['fast5_end'])
        self.assertAlmostEqual(z['curves']['MgSS1']['discharge']['capacity'],m['SS_Q'][0])
        self.assertNotEqual(z['curves']['MgSS3']['discharge']['capacity'],m['SS_Q'][2])
        for c in z['curves'].values():
            for b in c.values():
                self.assertLessEqual(b['low'],b['energy'])
                self.assertGreaterEqual(b['high'],b['energy'])
                self.assertAlmostEqual(b['energy'],b['capacity']*b['mean_V'],places=5)
        self.assertTrue(all(row['high'] < row['published_Ca_Wh_kg'] for row in
                            account.curves(z) if row['published_Ca_Wh_kg']))

    def test_break_even(self):
        z = account.measured()
        for row in account.controls(z):
            qbp, qmg = z['magnesium']['controls'][row['cycles']]
            dry = row['scale_mg_cm2']/.8
            totals = [dry+2.4+2.2+10.752, dry+.174*row['foil_um']]
            self.assertAlmostEqual(qbp*row['threshold_if_massless_common']/totals[0],
                                   qmg/totals[1])
            for extra in [0,20,1000,1e6]:
                self.assertGreaterEqual(qbp*row['threshold_all_common']/(totals[0]+extra)+1e-11,
                                        qmg/(totals[1]+extra))
        a,b,c = list(account.joint(z))[0],list(account.ca_limits(z)),list(account.budgets(z))
        self.assertLess(a['remaining_if_salt'],0)
        self.assertLess(b[0]['best_if_35'],100.)
        self.assertLess(b[5]['best_if_70'],100.)
        self.assertTrue(all(r['best_Wh_kg'] < 57 for r in c if 'film_solute' in r['case']))

    def test_pouch(self):
        z=account.measured()
        p=z['pouch']
        self.assertEqual((p['transitions'],p['same_markers'],p['shift']),(50,9,30))
        windows={r['pairs']:r for r in account.pouch(z)}
        a,b=windows['1-20'],windows['21-40']
        self.assertGreater(b['out_mWh_min'],a['out_mWh_max'])
        self.assertLess(b['return_max'],a['return_min'])
        self.assertLess(windows['48-50']['return_max'],.20)
        t=windows['1-50']
        self.assertAlmostEqual(p['first']['stop']+t['apparent_D_max']+t['apparent_C_max'],
                               p['final_low'])


class Inventory(unittest.TestCase):
    def test_toy(self):
        # d=[1,2,1], c=[1,3], M=2. Need alpha>=1 first and <=3/4 last.
        z=stock.stock([1,2,1],[1,3],2.,0.)
        self.assertEqual((z['alpha_min'], z['alpha_max']),(1.,.75))
        self.assertEqual((z['minimum_metal'],z['minimum_reserve']),(2.25,1))
        self.assertTrue(stock.stock([1,2,1],[1,3],2.,1.)['feasible'])
        with self.assertRaises(ValueError):
            stock.stock([3,2],[1],2.,0.)

    def test_uncertain_against_forward_reachability(self):
        # Independent interval propagation at fixed credit. A later recharge
        # cannot relax a violation at an earlier checkpoint.
        rng = random.Random(322)
        for i in range(150):
            n=rng.randrange(3,15)
            d=[rng.uniform(.2,2) for _ in range(n)]
            M=max(d)+rng.random()
            L=rng.random()
            num=d[:n-1] if i%2 else d[1:]
            ce=[rng.uniform(.8,1.15) for j in num]
            err = (i%5)*.01
            lo,hi=stock.uncertain(d,num,ce,err,M,L)
            exact=stock.stock(d,[v/e for v,e in zip(num,ce)],M,L)
            a,b=stock.uncertain(d,num,ce,0.,M,L)
            self.assertEqual(a<=b,bool(exact['feasible']))
            # Infeasible intervals can give different contradictory witnesses.
            if a<=b:
                self.assertAlmostEqual(a,exact['alpha_min'])
                self.assertAlmostEqual(b,exact['alpha_max'])
            for alpha in [j/20 for j in range(21)]+[lo,hi]:
                if not 0<=alpha<=1:
                    continue
                low=high=M-d[0]
                for q,v,e in zip(d[1:],num,ce):
                    low=max(0.,low+alpha*v/(e+err)-q)
                    high=min(M+L,high+alpha*v/(e-err))-q
                    if low>high+1e-10:
                        break
                self.assertEqual(low<=high+1e-10, lo-1e-10<=alpha<=hi+1e-10)

    def test_shifts(self):
        z=account.measured()
        for row in account.joint(z):
            self.assertGreater(row['ce_independent_threshold_pp'],.17)
            self.assertLess(row['ce_independent_threshold_pp'],.23)
            self.assertLess(row['remaining_if_closed'],.75)
            # Optimistic fill budget at a variable Mg split. All Mg
            # equivalents count once, including those carried by salt.
            ul=row['upper_fill_any_metal_uL']
            self.assertLess(ul,11.)
            self.assertGreater(ul,9.)
            self.assertAlmostEqual(
                row['closed_metal_mg_cm2']+
                ul*(account.APC-.4*24.305/1000)/stock.AREA,
                row['max_metal_plus_electrolyte_mg_cm2'])
        for v in z['magnesium']['stock']:
            if v['cycles']==225 and not v['ce_shift_pp']:
                self.assertEqual(bool(v['available_uL']),bool(v['feasible']))
                self.assertAlmostEqual(v['eta_min'],.99487264)


@unittest.skipUnless(os.environ.get('F18_DEVICE_SOURCE'),'external source replay disabled')
class Raw(unittest.TestCase):
    def test_replay(self):
        import source
        source.verify(Path(os.environ['F18_DEVICE_SOURCE']))


if __name__ == '__main__':
    unittest.main()
