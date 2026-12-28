"""Offline profile integration, controls, mass and mixed-positive checks."""
from dataclasses import replace
from itertools import product
from pathlib import Path
import os
from unittest import TestCase, main, skipUnless

import blend
import compare
import cycle
from limits import Recurring, truncate, inversion, required, support
from materials import exact_pair, scaled, level
from pair import (AREA, FOILS, KITABA, FORMULATION, MASS, BASE, K, Curve,
                  Model, raw, shape, tab_offset)
import run
import figure


class Profiles(TestCase):
    def test_curves(self):
        c = Curve([(0.,2.),(1.,4.),(3.,2.)])
        self.assertEqual(c.sample(.5),(3.,1.25))
        self.assertEqual(c.sample(2.),(3.,6.5))
        with self.assertRaises(ValueError):
            c.sample(3.1)
        with self.assertRaises(ValueError):
            Curve([(0,3),(0,2)])
        with self.assertRaises(ValueError):
            blend.tail(c,3.)
        for key in MASS:
            n = shape(key)
            lo,hi = shape(key,"lower"),shape(key,"upper")
            self.assertTrue(n.is_ordered(1))
            for a,b,x,y in zip(lo.y,hi.y,n.y,shape(key,"raw").y):
                self.assertTrue(a<=y<=b)
                self.assertAlmostEqual((a+b)/2,x)

    def test_totals(self):
        curves, inputs = raw()
        self.assertEqual(sum(len(curves[k].x) for k in
                             (*KITABA,"NMC","full_FG","rate_Si","rate_sulfide","rate_FG")),892)
        self.assertEqual(curves["O2"].total,216.8)
        self.assertAlmostEqual(inputs["Al"],170.74742,5)
        self.assertAlmostEqual(inputs["O2"],151.86916,5)
        self.assertAlmostEqual(tab_offset(),-.059864,6)
        for h in FORMULATION:
            self.assertTrue(curves[h].is_ordered(-1))

    def test_energy(self):
        for k, host, c in product(MASS,FORMULATION,(2.,2.4,3.)):
            t = Model(k,host,cutoff=c,delta_pos=level(host),delta_neg=.015,
                      added_drop=.02,stretch=.98)
            for m in (6.,20.,t.max_loading):
                r = t.run(m)
                # Independent knot merge and piecewise affine root.
                a = compare.rescale(raw()[0][host],m/1000,drop=-t.delta_pos)
                b = compare.rescale(shape(k),t.stretch,drop=-.035)
                expected = compare.discharge(a,b,c)
                self.assertAlmostEqual(expected.total,r.return_mAh,10)
                self.assertAlmostEqual(expected.integral[-1],r.net_mWh,10)
                self.assertAlmostEqual(r.preload_mAh+r.charge_mAh,6.)
                self.assertAlmostEqual(r.mean_V*r.return_mAh*1000/r.mass_mg,r.Wh_kg)

    def test_known_cell(self):
        ref = raw()[0]["full_FG"]
        self.assertAlmostEqual(ref.integral[-1]*.02293,9.708,3)
        nominal = list(compare.transfer())[1::9]
        self.assertGreater(nominal[-1][5],nominal[1][5])
        self.assertLess(nominal[-1][7],nominal[1][7])
        self.assertGreater(nominal[0][9],.28)
        self.assertLess(abs(nominal[-1][9]),.015)

    @skipUnless(os.getenv("F17_PAIR_SOURCE"),"supply local Kitaba files")
    def test_original(self):
        import extract
        extract.check(Path(os.environ["F17_PAIR_SOURCE"]))


class Cycling(TestCase):
    def test_readings(self):
        rows = list(cycle.counterparts())[1:]
        self.assertEqual(len(rows),150)
        self.assertLess(max(abs(q[-1]) for q in rows),.036)
        self.assertEqual([len(v) for v in cycle.ROWS.values()],[50]*3)
        # Check the retention assignment against the first and third cycles.
        k = {"FG":40,"sulfide":9,"Si":36}
        for name,start,_,_,ratio,_,_,e in list(cycle.cycles())[1:]:
            if not e:
                self.assertEqual(round(100*ratio)==k[name],start==3)

    def test_ordering(self):
        tests = list(cycle.thresholds())[1:]
        series = list(cycle.duty())[1:]
        for start,other,case,first,after,r,mass,err,pixels in tests:
            subset = [x for x in series if x[0]==start and x[2:5]==(other,4,case)]
            win = [x[1] for x in subset if x[-1]>1.]
            self.assertEqual(first,min(win,default=None))
            self.assertEqual(win,list(range(after,51)) if after else [])
            self.assertAlmostEqual(subset[-1][-1],r)
            self.assertAlmostEqual(r*(1-err)/(1+err),1.)
            self.assertAlmostEqual(r*subset[-1][5]/(subset[-1][5]+mass),1.)
            self.assertEqual(r>1,other=="sulfide")
        self.assertEqual(tests[0][3],47)
        self.assertAlmostEqual(tests[0][-1],5.71223028)

    def test_upper(self):
        data = [x for x in list(cycle.lifetime())[1:] if x[1]==50]
        self.assertAlmostEqual(max(x[6] for x in data),288.87330075)
        self.assertLess(max(x[7] for x in data),23)


class Budget(TestCase):
    def test_maximum(self):
        for t in [Model(c,delta_pos=tab_offset()) for c in KITABA]+[
                Recurring("sulfide",delta_pos=tab_offset()), Model("Si",precursor=40.)]:
            m,out,bound,n = t.optimize(.02)
            self.assertLessEqual(out.Wh_kg,bound+1e-9)
            self.assertLessEqual(bound-out.Wh_kg,.02)
            self.assertEqual(out,t.run(m))
            points = [t.run(t.max_loading*i/150.) for i in range(1,151)]
            self.assertTrue(all(a.net_mWh <= b.net_mWh+1e-10 for a,b in zip(points,points[1:])))
            self.assertLessEqual(max(a.Wh_kg for a in points),bound+1e-9)
            self.assertLess(n,50000)
        self.assertLess(Recurring("sulfide",added_drop=.1,
                                  delta_pos=tab_offset()).optimize(.02)[2],300)

    def test_stock(self):
        t,m = run.EXPERIMENT,compare.LOAD
        r = t.run(m)
        x = required(t,m,300)
        self.assertAlmostEqual(x,3.8224684,6)
        self.assertAlmostEqual(1000*truncate(t,m,r,x).net_mWh/r.mass_mg,300)
        a = Recurring("sulfide",delta_pos=tab_offset(),cycles=5)
        self.assertGreater(a.run(m).Wh_kg,300)
        self.assertLess(replace(a,cycles=6).run(m).Wh_kg,300)
        self.assertEqual(replace(a,cycles=1,multiple=1.4).run(m),r)
        for q in (0,.1,.9,1):
            avg = (q+.3)/2
            f = lambda u: truncate(t,m,r,u*r.return_mAh).net_mWh
            self.assertGreaterEqual(2*f(avg)+1e-12,f(q)+f(.3))
        self.assertEqual(replace(a,cycles=0).run(m), truncate(t,m,r,r.charge_mAh))

    def test_surplus(self):
        t,m = run.EXPERIMENT,compare.LOAD
        for key,name,sign in [("scale","stretch",1),("loss","added_drop",-1)]:
            z = inversion(t,m,300,key)
            self.assertGreater(replace(t,**{name:z+sign*.0001}).run(m).Wh_kg,300)
            self.assertLess(replace(t,**{name:z-sign*.0001}).run(m).Wh_kg,300)
        front,tail,extra,cost = support(t,m,300)
        self.assertAlmostEqual(front+tail,t.run(m).net_mWh)
        self.assertAlmostEqual((front+tail*cost)/.3,t.mass(m))
        self.assertAlmostEqual(extra,4.21755266)

    def test_reject(self):
        with self.assertRaises(ValueError):
            Model("FG",mode="raw")
        with self.assertRaises(ValueError):
            Model("Si").run(-1)
        with self.assertRaises(ValueError):
            Model("Si").run(50)
        with self.assertRaises(ValueError):
            Recurring("Si","Al")
        self.assertEqual(Model("Si",cutoff=5).run(10).return_mAh,0)
        self.assertIsNone(required(Model("Si"),BASE,500))
        with self.assertRaises(ValueError):
            scaled(Model("Si"),BASE,1.2)


class Blends(TestCase):
    def test_matching(self):
        scores = {}
        for h in blend.NAMES:
            t,m = exact_pair("pre",h,delta_pos=level(h))
            r = t.run(m)
            self.assertAlmostEqual(r.preload_mAh,4.)
            self.assertAlmostEqual(r.charge_mAh,8*93/195)
            self.assertAlmostEqual(.9*r.mass_mg, m*1.762/1.5+
                                   (3.28+2.3/.999+4000/K)*AREA+FOILS)
            a = truncate(t,m,r,r.charge_mAh)
            scores[h] = r.Wh_kg,a.Wh_kg
            energy,_,minimum,_,_ = scaled(t,m,1.5/1.762)
            self.assertAlmostEqual(a.Wh_kg,energy)
            self.assertEqual(a.return_mAh,a.charge_mAh)
            if h=="Al":
                self.assertAlmostEqual(minimum,16.47352932,6)
                self.assertAlmostEqual(energy,323.70432689,6)
                self.assertLess(scaled(t,m,.5)[1],300)
        self.assertGreater(scores["O2"][0],scores["Al"][0])
        self.assertLess(scores["O2"][1],scores["Al"][1])

    def test_prices(self):
        for k in blend.NAMES:
            c = raw()[0][k]
            for p in (1.,2.5,3.2,3.8,4.,5.):
                q,area = blend.tail(c,p)
                self.assertGreaterEqual(area,0)
                self.assertLessEqual(max(y-p*x for y,x in zip(c.integral,c.x)),area+1e-9)
                if 0<q<c.total:
                    self.assertAlmostEqual(c.sample(q)[0],p)
        for c,adj in product((2.,2.4,3.),(True,False)):
            a,b,d = list(blend.supporting(c,adj))
            self.assertEqual(a[2],"Al")
            self.assertAlmostEqual(a[-2],a[-1],7)
            for r in (b,d):
                self.assertLess(r[-2],a[-1])
                t,m = exact_pair("pre",r[2],cutoff=c,delta_pos=level(r[2],adj))
                full = t.run(m)
                spent = truncate(t,m,full,full.charge_mAh)
                self.assertLessEqual(spent.Wh_kg,r[-2]+1e-8)

    def test_threshold(self):
        bounds = [blend.envelope(e,.5)[0][0] for e in blend.ERRORS.values()]
        self.assertTrue(all(a<b for a,b in zip(bounds,bounds[1:])))
        self.assertLess(bounds[2],296)
        self.assertGreater(bounds[3],300)
        self.assertLess(blend.envelope(blend.ERRORS["wide"],.5,AREA,3.28,FOILS,.1)[0][0],232)
        t,m = exact_pair("pre","Al",hardware=0,sheet=0)
        a = t.run(m)
        b = truncate(t,m,a,a.charge_mAh)
        bare = b.net_mWh*1000/(m/.5+2.3/.999+4000/K)
        self.assertLessEqual(bare,bounds[0])
        self.assertLess(bounds[0]-bare,.001)

    def test_tables(self):
        run.run()
        figure.check()


if __name__ == "__main__":
    main()
