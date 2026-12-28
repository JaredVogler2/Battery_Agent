"""C77–78. Independent Bessel, phase, gain and optional workbook checks."""
import csv
from fractions import Fraction as Q
from math import pi
import os
from pathlib import Path
import sys
import unittest

import numpy as np
from scipy.optimize import linprog
from scipy.special import ive

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"scripts"))
import contact_diffusion as cd


def bessel(x, model):
    d = {"slab":1, "sphere":3}[model]
    z = np.sqrt(1j*x)
    return z*ive(d/2-1,z)/(d*ive(d/2,z))


def saved(name):
    with (cd.RESULTS/f"contact_diffusion_{name}.csv").open() as f:
        return list(csv.DictReader(f))


class Checks(unittest.TestCase):
    def test_independent_impedances(self):
        x = np.r_[np.geomspace(1e-9, 655360, 240), 400, 400.00001]
        for geom in cd.MODELS:
            z = bessel(x,geom)
            np.testing.assert_allclose(cd.kernel(x,geom),z,rtol=5e-11)
            for xi,truth in zip(x,z,strict=True):
                u,v = cd.exact_center(Q(str(xi)),geom)
                self.assertLess(abs(complex(u,v)-truth), float(cd.EPS))
            self.assertEqual(cd.exact_center(Q(0),geom),(1,0))
        with self.assertRaises(ValueError):
            cd.exact_center(Q(655361),"slab")

    def test_derivative_bounds(self):
        for geom,scale in (("slab",3),("sphere",15)):
            x = np.geomspace(.01,1e4,301)
            z = bessel(x,geom)
            deriv = (bessel(x*1.00001,geom)-bessel(x*.99999,geom))/.00002
            self.assertTrue(np.all(abs(deriv) <= z.imag + 2e-8))
            self.assertTrue(np.all(abs(deriv) <= x/scale + 2e-8))

    def test_gain_lp(self):
        a = np.array([.97,1.,.51,.18,.07])
        d = np.array([1.,1.01,1.92,5.2,8.])
        c = np.column_stack((1/d,-np.ones(len(a))))
        res = linprog([0,1],np.r_[c,c*[-1,1]],np.r_[a,-a])
        self.assertTrue(res.success)
        self.assertAlmostEqual(res.fun,cd.costs(a,d),places=10)

    def test_fixed_time_search(self):
        w = 2*pi*np.geomspace(.01,5.,8)
        for model in cd.MODELS:
            den = bessel(2.5*w,model)+1j*np.outer([.6,3.],w)
            a = np.array([[1.1],[1.3]])/abs(den)
            for ratio in (None,5.):
                err,x,y = cd.fixed_times(w,a,model,[2.5],ratio)
                self.assertLess(err[0],1e-10)
                self.assertAlmostEqual(x[0],.6)
                self.assertAlmostEqual(y[0],3.)

    def test_strict_quadratics(self):
        # Vertex, endpoint and concave cases. Exact equality must fail.
        self.assertFalse(cd.positive((1,-2,1),2,False))
        self.assertFalse(cd.positive((1,-2,1),1,True))
        self.assertTrue(cd.positive((1,-2,1),2,True))
        self.assertTrue(cd.positive((1,-2,2),2,False))
        self.assertTrue(cd.positive((-1,2,1),2,False))
        self.assertFalse(cd.positive((-1,2,1),2,True))

    def test_phase_direction(self):
        x, f = Q(10), Q(2,5)
        for geom in cd.MODELS:
            for r in (Q(5),Q(20)):
                b = bessel(float(x*f),geom)
                weak = np.linspace(30,40,101)*float(f)
                delta = np.angle((b+1j*weak)/(b+1j*weak/float(r)))
                for upper in (False, True):
                    for threshold in (Q(".2"), Q(".8")):
                        check = cd.phase_test(geom,x,Q(1),f,Q(30),Q(40),r,threshold,upper)
                        compare = max(np.tan(delta)) < float(threshold) if upper else (
                            min(np.tan(delta)) > float(threshold))
                        self.assertEqual(check,compare)

    def test_saved_brackets(self):
        rows = saved("witnesses")
        bounds = saved("certificates")
        for geom,low,high in (("slab",5.138,5.139), ("sphere",7.177,7.178)):
            self.assertTrue(any(x["model"]==geom and x["ratio"]=="20" and
                                float(x["upper_pct"])==high for x in rows))
            self.assertTrue(any(x["model"]==geom and x["r"]=="20" and
                                float(x["peak_pct"])==low and x["result"]=="impossible"
                                for x in bounds))


@unittest.skipUnless(os.getenv("NIU_WORKBOOK"), "set NIU_WORKBOOK for source checks")
class SourceChecks(unittest.TestCase):
    def test_published_witnesses(self):
        raw = cd.source(Path(os.environ["NIU_WORKBOOK"]))
        f,x,y = np.asarray(raw).T
        a = np.array([x/x.max(), y/y.max()])
        for row in saved("witnesses"):
            model = row["model"]
            beta,t,r,gx,gy = [Q(row[k]) for k in ("beta","t_X","ratio","g_X","g_Y")]
            cd.certify_witness(raw,model,beta,t,r,gx,gy,Q(row["upper_pct"])/100)
            b = bessel(f*float(beta),model)
            for mult in (1.,10.,1e8) if row["all_larger_ratios_upper_pct"] else (1.,):
                den = b+1j*np.outer([float(t)/mult,float(t*r)],f)
                pred = np.array([[float(gx)],[float(gy)]])/abs(den)
                limit = "upper_pct" if mult==1 else "all_larger_ratios_upper_pct"
                self.assertLess(100*np.max(abs(pred-a)),float(row[limit]))
        with self.assertRaises(ArithmeticError):
            cd.certify_witness(raw,model,beta,t,r,gx,gy,Q(".001"))

    def test_raw_replay(self):
        cd.run(Path(os.environ["NIU_WORKBOOK"]))


if __name__ == "__main__":
    unittest.main()
