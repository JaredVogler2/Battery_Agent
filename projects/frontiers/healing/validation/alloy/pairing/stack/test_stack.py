"""Offline by default. Optional raw workbooks and original PDFs in sources.md."""
import csv
import itertools
import os
from pathlib import Path
import sys
import unittest

import published
import screen as m
import gel_window as gw


def table(name):
    return m.read(m.HERE/(name+".csv"))


def select(name, **keys):
    row, = (r for r in table(name) if all(
        (r[k] == v if isinstance(v, str) else float(r[k]) == v) for k,v in keys.items()))
    return row


class StackTests(unittest.TestCase):
    def test_replay(self):
        for name, rows in m.outputs().items():
            self.assertEqual((m.HERE/(name+".csv")).read_text(), published.table(rows))

    def test_crossing_and_vertical(self):
        a = [(0.,4.), (1.,3.5), (1.,3.25), (4.,2.5)]
        E,Q,q,w,lo,hi = published.window(a,3.)
        self.assertEqual((Q,q,w),(4, 2., 3.75+3.125))
        self.assertTrue(lo < w < hi and E > w)
        self.assertEqual(published.window([(0.,4.), (2.,3.), (3.,3.), (4.,2.)],3.)[2], 2.)
        self.assertEqual(published.window([(0.,4.), (7.,3.)],3.,True)[:4], (7.,2.,2.,7.))
        with self.assertRaises(ValueError):
            published.window([(0.,4.), (2.,4.1), (3.,2.)], 3.)

    def test_mass_and_pressure(self):
        for temp in (25,50):
            s = m.kim_stack(temp,"thin5")
            # Independent g-per-stack calculation using bulk density times volume.
            dry = (22*50*.0015*2.6989 + 23*10.2*5.2*.0006*8.96
                   + 44*(50*s.pos + 10.2*5.2*(s.neg+s.sep))/1000)
            self.assertAlmostEqual((dry+s.hardware())/.9, 2.2*s.all_in)
            energy = s.all_in*.30
            self.assertAlmostEqual(s.allowance(energy), s.hardware())
            self.assertGreater(s.neg, m.kim_stack(temp,"stock_axial").neg)
        # When the pressure allowance is exhausted, 300 is the predicted ceiling.
        case = select("kim_limits",temp_C=50,terminal_V=3,plot_stress=1,rise_V=.05)
        limit = float(case["max_stroke_for300_pct"])
        self.assertTrue(4.5 < limit < 4.6)
        s = m.replace(s,stroke_fraction=.01*limit)
        self.assertAlmostEqual(s.density(m.cropped(50,3.,1,.05)), 300., places=7)
        self.assertLess(float(case["thin5_double_Whkg"]),296.)

    def test_normalizations(self):
        for row in table("pouch"):
            q,w,e,lo,hi = [float(row[k]) for k in
                           ("window_mAh_g_CAM","window_Wh_kg_CAM","Wh_kg_CAM","low_step","high_step")]
            self.assertTrue(float(row["terminal_V"]) <= w/q <= 4.25)
            self.assertTrue(lo <= w <= hi and w <= e)
        row = select("controls",cycle=30,terminal_V=3.)
        self.assertAlmostEqual(float(row["co_over_free_reported_Whkg"]),
                               float(row["implied_CAM_fraction_ratio"])*
                               float(row["co_over_free_active_Whkg"]))
        self.assertGreater(float(row["max_extra_pressure_g_to_tie"]),5)
        self.assertLess(float(select("controls",cycle=30,terminal_V=3.2)["Lee_margin_Whkg"]),0)
        case = select("sizing",cycle=30,terminal_V=3.)
        self.assertLess(float(case["Whkg_1pct_upper_electrodes"]),299.)
        self.assertGreater(float(case["positive_active_fraction_for_300"]),.91)
        self.assertLess(float(case["max_other_mg_25mgCAM"]),0.)
        self.assertGreater(float(select("sizing",cycle=30,terminal_V=2.)["max_other_mg_25mgCAM"]),0.)

    def test_linear_scaling(self):
        base = m.Stack(31.4,2.,8.2,50.,5.)
        for r in table("loading"):
            e = float(r["E_window_mWh_cm2"])
            for goal in (250,300):
                scale = r["min_CAM_mg_"+str(goal)]
                if not scale:
                    self.assertLess(base.heavier(1e7).density(e*1e7),goal)
                else:
                    t = float(scale)/25.
                    self.assertAlmostEqual(base.heavier(t).density(e*t), goal, places=6)

    def test_ratio_by_vertices(self):
        # Independent minimization on the clipped two-voltage rectangle.
        x = [3., 2.8, 2.6, 2.3, 2.2]
        y = [3.1, 2.55, 2.4, 2., 2.05]
        low, high = 2.5, 4.3
        corners = [(low,low),(low,low/.98),(.98*high,high),(high,high),(high,low)]
        brute = min(sum(a*v[0] for a,v in zip(x,vv))/sum(b*v[1] for b,v in zip(y,vv))
                    for vv in itertools.product(corners,repeat=len(x)))
        self.assertAlmostEqual(brute,.98*published.weighted_min(x,y,low/.98,high))
        r = select("gel",panel="5c",baseline="LE_pressure")
        self.assertTrue(float(r["min_weighted_ratio"]) > 1 > float(r["min_weighted_99_98"]))
        self.assertEqual(r["last_nonwinning_prefix"], "100")

    def test_budget(self):
        for r in table("gel_window"):
            self.assertLess(float(r["first_low"]),float(r["first_Wh"]))
            self.assertLess(float(r["first_Wh"]),float(r["first_high"]))
            self.assertLessEqual(float(r["upper_50mV_Wh"]),4.30*1.01*float(r["late_Ah"]))
        r = select("gel_inventory",positive_mAh_g=210,fill_retained=1.,floor_V=3.)
        self.assertTrue(269 < float(r["first_Whkg"]) < 270)
        self.assertTrue(278 < float(r["cycle400_upper50mV_Whkg"]) < 279)
        self.assertLess(float(r["mass_margin_last_upper50_300_g"]),-2.67)
        self.assertGreater(float(r["mass_margin_last_upper50_250_g"]),4.1)

    def test_inverse_area(self):
        # A linear discharge from 4.25 to 2.5 V across 4 Ah.
        pts = [(373+x*358,78+x*299) for x in (0.,.25,.5,.75,1.)]
        e,q = gw.envelope(pts,3.,5.)
        self.assertAlmostEqual(q,4*1.25/1.75)
        self.assertAlmostEqual(e,q*(4.25+3.)/2)
        self.assertLess(gw.envelope(pts,3.,5.,-1)[0],e)
        self.assertGreater(gw.envelope(pts,3.,5.,1)[0],e)
        fun = lambda u: gw.envelope(pts,3.,u,1,.05)[0]
        self.assertGreaterEqual(fun(2.)+1e-10, (fun(.5)+fun(3.5))/2)


class Raw(unittest.TestCase):
    @unittest.skipUnless(os.getenv("F17_STACK_SOURCE"),"source workbooks and Liu SI")
    def test_papers(self):
        folder = Path(os.environ["F17_STACK_SOURCE"])
        published.check(dict(published.raw(folder)), False)
        published.check({"gel_window":gw.budget_rows(folder)},False)
        x = gw.red_branch(folder)
        for f in (2.5,3.,3.2):
            r = select("gel_window",floor_V=f,basis="cycle400")
            cap = 1.01*float(r["late_Ah"])
            threshold = float(r["required_uplift_V"])
            target = .30*3.7*3440/346.3
            lower = gw.envelope(x,f,cap,1,threshold-.001)[0]
            upper = gw.envelope(x,f,cap,1,threshold+.001)[0]
            self.assertLess(lower,target)
            self.assertGreater(upper,target)

    @unittest.skipUnless(os.getenv("F17_KIM_SOURCE"),"original Kim.pdf")
    def test_kim(self):
        import fitz
        import numpy as np
        sys.path.insert(0,str(m.VAL))
        import kim_source
        folder = Path(os.environ["F17_KIM_SOURCE"])
        path = published.source(folder,published.KIM)
        for filename, rows in (("kim_markers",kim_source.recover_plots(folder)),
                               ("kim_dense",kim_source.dense_profiles(folder))):
            with (m.VAL/(filename+".csv")).open() as f:
                self.assertEqual(list(csv.reader(f)),[list(map(str,row)) for row in rows])
        with fitz.open(path) as doc:
            for t,idx,y,x0,w,k in ((25,176,278,107,447,12),(50,186,250,108,464,14)):
                im = fitz.Pixmap(doc,idx)
                colors = np.frombuffer(im.samples,dtype="u1").reshape(im.height,im.width,im.n)
                r,g,b = colors[y,320:490,:3].astype(int).T
                mask = np.frombuffer(fitz.Pixmap(doc,idx+1).samples,dtype="u1")
                trace = (r-g>13)&(b-g>14) if t==25 else (r-g>26)&(r-b>24)
                pixels = np.nonzero(trace & (mask.reshape(im.height,im.width)[y,320:490]>120))[0]+320
                self.assertAlmostEqual(k*(np.median(pixels)-x0)/w,
                                       m.kim_profile(t,3.)[1],delta=.05)


if __name__ == "__main__":
    unittest.main()
