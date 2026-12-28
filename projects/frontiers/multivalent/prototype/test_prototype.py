"""Independent inventory proof, sensitivity and source checks."""
import csv
from itertools import product
import os
from pathlib import Path
import sys
import unittest

import numpy as np
from scipy.optimize import linprog

sys.path.insert(0,str(Path(__file__).resolve().parent))
import inventory as inv


def lp(pairs,h):
    """Maximize reduction into store with independent continuous branch choices."""
    cap = np.array(pairs).reshape(-1)
    sign = np.tile([1.,-1.],len(pairs))
    accum = np.tril(np.ones((len(cap),len(cap))))*sign
    res = linprog(-(sign>0).astype(float),np.vstack((accum,-accum)),
                  np.r_[np.full(len(cap),h),np.zeros(len(cap))],
                  bounds=list(zip(np.zeros(len(cap)),cap)))
    if not res.success:
        raise ArithmeticError(res.message)
    return cap[::2].sum()+res.fun


class Inventory(unittest.TestCase):
    def test_hidden_sink(self):
        import reset
        with (inv.HERE/'reset.csv').open() as f:
            self.assertEqual(list(csv.reader(f)),list(reset.calculate()))
        ua = float(list(reset.calculate())[-1][-1])
        self.assertAlmostEqual(ua,1.2756,places=4)
        stored = 0.
        with (inv.HERE/'cycles.csv').open() as f:
            for row in csv.DictReader(f):
                for sign,key in ((1,'reduction'),(-1,'oxidation')):
                    stored += float(row[key])*(sign-ua/(2*inv.Q/25))
                    self.assertGreaterEqual(stored,0.)
                    self.assertLessEqual(stored,5*inv.Q+.0001)

    @classmethod
    def setUpClass(cls):
        cls.rows = [r for r in inv.read() if r["source"]=="pdf"]
        cls.pairs = inv.charge(cls.rows)

    def test_tables(self):
        inv.run()

    @unittest.skipUnless(os.getenv("F13_SOURCE"),"optional online source check")
    def test_public_sources(self):
        inv.run(source=True)

    def test_stores(self):
        rng = np.random.default_rng(41)
        for cap in [inv.Q,2*inv.Q,5*inv.Q,inv.budget(2),inv.budget(7),0,1e4]:
            for pairs in (self.pairs,rng.uniform(0,800,(8,2))):
                a,b,state = inv.spill(pairs,cap)
                self.assertAlmostEqual(a,lp(pairs,cap),7)
                self.assertAlmostEqual(state,sum(x-y for x,y in pairs)-a+b,7)

    def test_peaks_and_branches(self):
        series = list(inv.audit(self.rows))
        self.assertEqual(len(series),15)
        self.assertAlmostEqual(series[-1]["peak"],1939.32,2)
        self.assertLess(series[-1]["after_return"],inv.budget(2))
        self.assertAlmostEqual(series[-1]["required_x"],6.58,2)
        self.assertEqual([r["first_peak_over"] for r in inv.ceilings(self.rows)],[1,4,12,13,2])
        self.assertLess(inv.budget(2),series[13]["peak_low"])
        self.assertGreater(inv.budget(1.8,.63,.105),series[-1]["peak"])
        self.assertLess(series[-1]["peak_high"],.8*inv.budget(2,1))

    def test_shared_axes(self):
        rows = self.rows[:3]
        brute = []
        for z,t,*errors in product((-1,1),repeat=8):
            sample = []
            for i,r in enumerate(rows):
                s = r["scale"]
                sample.append(dict(y0=r["y0"]+z*s/2,y500=r["y500"]+t*s/2,
                                   yR=r["yR"]+2*s*errors[2*i],yO=r["yO"]+2*s*errors[2*i+1]))
            brute.append(list(inv.peaks(inv.charge(sample)))[-1][0])
        np.testing.assert_allclose(inv.peak_range(rows,2,.5),[min(brute),max(brute)])

    def test_two_rasters(self):
        alt = [r for r in inv.read() if r["source"]=="jpg"]
        self.assertLess(np.max(abs(np.array(self.pairs)-inv.charge(alt))),2.)
        with (inv.HERE/"profiles.csv").open() as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows),36)
        for r in rows:
            err = float(r["b_minus_c"])
            if r["cycle"]=="10" and r["branch"]=="O":
                self.assertLess(err,-16)
            else:
                self.assertLess(abs(err),6)

    def test_matched_charge(self):
        for r in inv.matched():
            self.assertAlmostEqual(r["mass_basis_mg"]*r["mAh_g_original"]/1000,r["cell_mAh"])
            self.assertAlmostEqual(r["cell_mAh"]*3.6/inv.F,r["delta_x"]*2e-5)
        self.assertAlmostEqual(sum(r["increment"] for r in inv.stages()),.86*inv.PER_MOL/(inv.V2O5+.14*inv.CA))
        self.assertAlmostEqual(inv.budget(2)*.002,60e-6*inv.PER_MOL)


if __name__=="__main__":
    unittest.main()
