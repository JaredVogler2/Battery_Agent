"""Synthetic C67–68 proofs and optional replay of the pinned Niu workbook."""
import csv
from itertools import permutations
import math
import os
from pathlib import Path
import random
from statistics import mean, median
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import optical_depth as od


def direct(obs, anchors, s, e, t, factor=1.):
    """Independent inversion by bisection in size and all ordered comparisons."""
    def size(t, f):
        if f <= 0:
            return math.inf
        if f >= 1:
            return 0.
        a,b = 2*t, 6*t/f
        for _ in range(60):
            d = (a+b)/2
            if 1-((d-2*t)/d)**3 > f:
                a = d
            else:
                b = d
        return b
    boxes = [(x, a*(1-s), b*(1+s)) for x,a,b in anchors]
    boxes += [(x, size(t, f+e), size(t*factor, f-e)) for x,f in obs]
    return all(a <= b+1e-8 for x,a,_ in boxes for y,_,b in boxes if x <= y)


class TestDepth(unittest.TestCase):
    def test_geometries(self):
        for model in ("six","five","thin"):
            for f in (.01,.1,.3,.9):
                self.assertAlmostEqual(od.shell(od.depth(f, model),model),f)
        self.assertAlmostEqual(od.shell(.1,"six"), 1-.8**3)
        self.assertAlmostEqual(od.shell(.1,"five"), 1-.8**2*.9)
        ex = od.example()
        self.assertLess(ex["printed_thin_cells"], ex["cuboid_thin_cells"])
        self.assertLess(ex["cuboid_thin_cells"], ex["cuboid_exact_cells"])

    def test_ties_and_order(self):
        obs = [(1,.2), (1,.1), (2,.09)]
        self.assertAlmostEqual(od.reversal(obs), .05)
        a = [(1,120.,120.), (2,100.,100.)]
        self.assertAlmostEqual(od.scale_floor(a), 1/11)
        with self.assertRaises(ValueError):
            od.bounds(obs, a, .09)
        self.assertAlmostEqual(od.optimum(od.bounds(obs, [], 0), .05), .05)
        self.assertEqual(od.interval(od.bounds(obs, [], 0),.05), (0., math.inf))

    def test_extrema_against_independent_insertion(self):
        rng = random.Random(67)
        for _ in range(35):
            obs = [(x, rng.uniform(.04,.24)) for x in [1,2,2,3,4,5]]
            cal = [(1,100.,120.), (3,140.,160.), (5,170.,200.)]
            s = rng.random()*.2
            boxes = od.bounds(obs,cal,s)
            rev = od.reversal(obs)
            e = od.optimum(boxes,rev)
            a,b = od.interval(boxes,e)
            for t in [a,b,1.,2.,3.]:
                threshold = od.tolerance(boxes, rev, t)
                self.assertTrue(direct(obs,cal,s,threshold,t))
                self.assertFalse(direct(obs,cal,s,threshold-1e-7,t))
            lo,hi = od.interval(boxes,e-1e-7)
            self.assertTrue(e-1e-7 < rev or lo > hi)
            ratio = od.spread(obs,boxes,.01)
            t = od.interval(boxes,.01)[1]
            self.assertTrue(direct(obs,cal,s,.01,t,ratio))
            self.assertFalse(direct(obs,cal,s,.01,t,ratio-1e-7))

    def test_horizontal_touching(self):
        # At exactly 20% intensity uncertainty the endpoints just meet.
        p = [(2.,1.,.05),(3.,1.,.1)]
        out = {round(r["intensity_pct"]): r for r in od.intensity(p, [])}
        self.assertAlmostEqual(out[20]["min_pp"],2.5)
        self.assertAlmostEqual(out[30]["min_pp"],0.)
        self.assertAlmostEqual(out[20]["zero_inf_intensity_pct"],20.)

    def test_horizontal_permutation_baseline(self):
        # No touching interval endpoints. Enumerate every attainable strict order.
        x = (1., 1.052, 1.306, 1.564, 1.694)
        y = (.07, .093, .075, .052, .096)
        points = [(a,1.,b) for a,b in zip(x,y)]
        for row in od.intensity(points, []):
            v = row["intensity_pct"]/100
            feasible = []
            for p in permutations(range(len(x))):
                pairs = [(i,j) for k,i in enumerate(p) for j in p[k+1:]]
                if all(x[i]*(1-v) < x[j]*(1+v) for i,j in pairs):
                    feasible.append(50*max([0.]+[y[j]-y[i] for i,j in pairs]))
            self.assertAlmostEqual(row["min_pp"], min(feasible))

    def test_aggregate_controls(self):
        with (od.OUT/"optical_depth_nonparametric.csv").open() as fh:
            rows = list(csv.DictReader(fh))
        self.assertEqual(len(rows),30)
        for r in rows:
            self.assertEqual(bool(r["min_pp"]),bool(int(r["compatible"])))
            if int(r["compatible"]):
                self.assertLessEqual(float(r["order_pp"]),float(r["min_pp"]))
                self.assertLessEqual(float(r["delete_one_min_pp"]), float(r["min_pp"]))
                self.assertLessEqual(float(r["spread_1pp"]),float(r["spread_zero"]))

    @unittest.skipUnless(os.getenv("NIU_WORKBOOK"), "set NIU_WORKBOOK to replay source")
    def test_replay(self):
        path = os.environ["NIU_WORKBOOK"]
        od.replay(path)
        points, cal = od.load(path)
        self.assertEqual((len(points),len(cal)),(29,12))
        self.assertEqual(sorted(round(h-g) for _,g,h in cal),[0]*8+[4,6,7,8])
        # Through-origin fits cancel exactly out of the median-depth forecast.
        errors = []
        for x,_,f in points:
            v = median((1-(1-p)**(1/3))*(y/x)**(1/3) for y,_,p in points if y != x)
            errors.append(abs(1-(1-v)**3-f))
        self.assertAlmostEqual(100*mean(errors), .829186007)
        obs = [(x,f) for x,_,f in points]
        ref = od.anchors(cal,points,"20g")
        self.assertFalse(direct(obs,ref,.05,.0391,2*od.CELL))
        self.assertTrue(direct(obs,ref,.05,.0392,2*od.CELL))
        self.assertFalse(direct(obs,ref,.05,.01721,2.54251*od.CELL))
        self.assertTrue(direct(obs,ref,.05,.01723,2.54251*od.CELL))


if __name__ == "__main__":
    unittest.main()
