"""Run python3 -B test_bridge.py. Set F19_CELL / F19_BRIDGE to verify sources too."""
from itertools import combinations, product
from math import fsum
import os
from pathlib import Path
import unittest
import numpy as np

import bounds
import chart
import evidence
import margins
import models
import pair
import replay
import score
from evidence import read


class Bounds(unittest.TestCase):
    def test_exhaustive(self):
        # Direct enumeration over voltage subsets, allowing either no dropouts
        # or arbitrary skipped bins. Positive output dominates discarding a bin.
        for w,eta,upper in product(([1,2,6,3,5], [200,50,1,.01,.001]),(.89,.94),(0,1)):
            n = len(w)
            deficit = [16*(k+upper)/n for k in range(n)]
            opt, smooth = bounds.optimize(w, eta, upper, n)
            for k,(full,_,clip,_) in enumerate(opt,1):
                cases = []
                for levels in combinations(deficit,k):
                    loss = 0.
                    for d,e in zip(deficit,w):
                        allowed = [b for b in levels if b>=d]
                        if allowed:
                            v = 48-d
                            j = v/(v+min(allowed)/eta)
                            loss += e*(1-j*(v+min(allowed))/v)
                        else:
                            loss += e
                    cases.append((loss,max(levels)))
                self.assertAlmostEqual(clip,min(x for x,_ in cases))
                self.assertAlmostEqual(full,min(x for x,y in cases if y==deficit[-1]))
            self.assertAlmostEqual(smooth,opt[-1][0])
        self.assertLess(opt[0][2],opt[0][0])

    def test_bins_cover_crossings(self):
        p=[(.2,56.),(1.,40.),(1.,38.),(1.2,42.),(1.8,54.)]
        # 48->40 over .4 Ah, 38->42 over .2 Ah, 42->48 over .3 Ah
        self.assertAlmostEqual(sum(replay.bin_energy(p,7)), .4*44+.2*40+.3*45)
        with self.assertRaises(ValueError):
            replay.bin_energy([(0,39),(.05,38),(.04,38)])
        with self.assertRaises(ValueError):
            bounds.optimize([1.,-1.],.90,True,1)

    def test_refinement(self):
        for w in bounds.group_bins(read('bins.csv')).values():
            coarse=[sum(w[j:j+4]) for j in range(0,len(w),4)]
            for high in (0,1):
                fine,cont=bounds.optimize(w,.92,high,4)
                old,legacy=bounds.optimize(coarse,.92,high,4)
                sign=1 if high else -1
                for (a,_,ac,_),(b,_,bc,_) in zip(fine,old):
                    self.assertLessEqual(sign*(a-b),1e-8)
                    self.assertLessEqual(sign*(ac-bc),1e-8)
                self.assertLessEqual(sign*(cont-legacy),1e-8)

    def test_saved_bounds(self):
        bounds.analyze(read("bins.csv"))
        score.replay()
        chart.replay()
        for r in read('levels.csv'):
            if float(r['branch_eta_pct']) != 92.:
                continue
            self.assertLessEqual(float(r['gain98_lo_Wh']),float(r['gain98_hi_Wh']))
            if r['levels']=='1':
                self.assertLess(float(r['clipped_gain98_hi_Wh']),-.54)
            elif r['levels']=='2':
                self.assertLess(float(r['gain99_hi_Wh']),-.54)
        self.assertLess(max(float(r["regret_cap_Wh"]) for r in read("transfer.csv")),.042)
        for r in read('floors.csv'):
            if int(float(r['branch_eta_pct']))==92:
                self.assertLess(float(r['min14p4_vs98_Wh']),0.)

    def test_floor_break_even(self):
        v = np.array([32.,41.,46.5,49.])
        w = np.array([2.,20.,40.,15.])
        target = margins.allowed(v,w,.92,8.)
        self.assertAlmostEqual(margins.budget(v,w,.92,target),8.)
        self.assertIsNone(margins.budget(v,w,.92,.1))


class Maps(unittest.TestCase):
    def test_plot_and_range(self):
        # Independent nominal W and eta charts at matching currents
        self.assertAlmostEqual(models.pass48(11.7),3.73,delta=.05)
        self.assertAlmostEqual(models.pass48(11.7,"loss_W"),3.69,delta=.05)
        for v in [24.,48.,60.,80.]:
            for j in [7.,10.,13.]:
                eta = models.line('i9C48','eta_pct',v)(j)
                w = models.line('i9C48','loss_W',v)(j)
                self.assertAlmostEqual(w,48*j*(100/eta-1),delta=.5)
        with self.assertRaises(ValueError):
            models.series('fixed18',50.1,11.7)
        with self.assertRaises(ValueError):
            models.line("i9C48","eta_pct",30)(14.5)
        with self.assertRaises(ValueError):
            pair.solve(49.06,13.497,('RSD',),0.,'eta_pct')

    def test_operating_point(self):
        for v,i,route in product((32.,41.,49.06),replay.AMPS,models.SPECS):
            j,lift,heat = models.series(route,v,i)
            eta=models.line(models.SPECS[route][0],'eta_pct',v)(j)/100
            self.assertAlmostEqual(j+j*lift/(eta*v),i,places=7)
            self.assertAlmostEqual(heat,lift*j*(1/eta-1),places=6)
            self.assertGreater(heat,0)
            j,lift,heat = pair.solve(v,i,("DCM5","DCM12"),0.,'loss_W')
            total=sum(models.line(k,"loss_W",v)(j) for k in ("DCM5","DCM12"))
            self.assertAlmostEqual(heat,total,places=6)
        for v in [32.,42.,48.,56.,68.224]:
            j,w=models.regulator(v,11.7)
            self.assertAlmostEqual(j*48/11.7/v,models.line("i9C48","eta_pct",v)(j)/100,
                                   places=7)

    def test_exchange(self):
        evidence.save("contact.csv",margins.contact())
        evidence.save("entry.csv",[models.startup(r,i) for i in replay.AMPS for r in models.SPECS])
        for r in read('entry.csv'):
            if r['route']=='fixed18':
                self.assertGreater(float(r["necessary_fixed_trim_min_V"]),
                                   float(r["necessary_fixed_trim_max_V"]))
            else:
                self.assertLess(float(r['end_ripple_stress_V']),48.)
        for r in read('contact.csv'):
            self.assertGreater(float(r['mismatch']),17.)
        for r in read('choice.csv'):
            saving=float(r['exchange_settled_saving_Wh'])-float(r['hold_cost_Wh'])-float(r['extra_transfer_Wh'])
            self.assertAlmostEqual(float(r['exchange_gain_Wh']),saving,places=6)
            self.assertEqual(saving>0,r['first']=='DCM5')

    def test_comparator_bookkeeping(self):
        refs=read('regulator.csv')
        for r in read('routes.csv'):
            ref=next(k for k in refs if all(k[key]==r[key] for key in ('cycle','plot','input_A')))
            self.assertAlmostEqual(float(ref['ideal98_delivered_Wh'])+float(r['vs98_Wh']),
                                   float(r['delivered_Wh']),places=6)
            self.assertAlmostEqual(float(ref['direct_delivered_Wh'])+float(r['vs_direct_Wh']),
                                   float(r['delivered_Wh']),places=6)
        self.assertLess(max(float(r['hi_vs98_Wh']) for r in read('stress.csv')),-.82)
        self.assertTrue(any(float(r['hi_vs_i9C_byp_Wh'])>0 for r in read('stress.csv')))


class External(unittest.TestCase):
    @unittest.skipUnless(os.getenv("F19_BRIDGE"), "manufacturer cache absent")
    def test_sources(self):
        evidence.save("knots.csv",evidence.extract(Path(os.environ['F19_BRIDGE'])))

    @unittest.skipUnless(os.getenv("F19_CELL"), "Song workbook absent")
    def test_battery(self):
        cache=Path(os.environ['F19_CELL'])
        replay.replay(cache)
        pair.replay(cache)
        margins.replay(cache)
        # Recompute the cycle-5 discharge at midpoint resolution.
        n,p = next(replay.profiles(cache,False))
        a,b = replay.run(n,p,11.7,quad=((0.,1.),))
        for samples,file,k in ((a,'routes.csv','delivered_Wh'),(b,'regulator.csv','regulator_loss_Wh')):
            for x,y in zip(samples,read(file)):
                self.assertAlmostEqual(x[k],float(y[k]),delta=.002)


if __name__ == '__main__':
    unittest.main()
