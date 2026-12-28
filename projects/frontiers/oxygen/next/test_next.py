"""Checks for F09, including independent numerical integration and a binned LP."""
from fractions import Fraction as Q
from math import comb
import os
from pathlib import Path
import sys
import unittest

import numpy as np
from scipy.optimize import linprog

sys.path.insert(0,str(Path(__file__).resolve().parent))
import partition as p
from voltage import verify_pdf, power, primitive, HERE
from balance import SHARE, read


def sampled(cycle,n=2000):
    """Bernstein evaluation, directly from rounded source controls."""
    import csv
    xx,yy = [],[]
    t = np.linspace(0.,1.,33)
    with (HERE/"paths.csv").open() as f:
        for row in csv.DictReader(f):
            if int(row["cycle"])!=cycle:
                continue
            order = 3 if row["kind"]=="c" else 1
            def evaluate(axis):
                return sum(comb(order,i)*(1-t)**(order-i)*t**i*float(row[axis+str(i)])
                           for i in range(order+1))
            xx.extend(evaluate("x"))
            yy.extend(evaluate("y"))
            base = float(row["two_V_y"])
            step = base-float(row["five_V_y"])
    q = (xx[0]-np.asarray(xx))/(xx[0]-xx[-1])
    v = 2+3*(base-np.asarray(yy))/step
    return np.interp((np.arange(n)+.5)/n,q,v)


def binned(cycle,high):
    y,u,d,_ = read(cycle)
    f = float(SHARE[cycle])
    v = sampled(cycle)
    n = len(v)
    # Variable j equals oxygen charge in bin j, then b and gain.
    rows = []
    for i in range(5):
        prefix = (np.arange(n)<i*n//4).astype(float)
        rows.extend([np.r_[-prefix,1,-float(y[i]+u[i])],
                     np.r_[prefix,-1,max(0.,float(y[i]-d[i]))]])
    result = linprog(np.r_[(-1 if high else 1)*v,0,0],rows,np.zeros(10),
                     [np.r_[np.ones(n),0,0]],[f],
                     bounds=[(0,1/n)]*n+[(0,None)]*2)
    if not result.success:
        raise ArithmeticError(result.message)
    return float(v@result.x[:-2]/f)


class Attribution(unittest.TestCase):
    def test_integral(self):
        # x=t^3, V=5-3t. Integral 5-9/4.
        self.assertEqual(sum(primitive(power([Q(0)]*3+[Q(1)]),power([Q(5),Q(2)]))),Q(11,4))
        for cycle in SHARE:
            v = sampled(cycle,100000)
            self.assertAlmostEqual(float(p.curve(cycle).mean),float(v.mean()),5)
            area = np.maximum(v-3.4,0).mean()
            self.assertAlmostEqual(float(p.signed_bound(cycle)["area_upper_V"]),float(area),5)

    def test_lp(self):
        for c,f in SHARE.items():
            for high in (False,True):
                target = p.side(c,f,1,False,high)[0]
                self.assertAlmostEqual(float(target),binned(c,high),4)

    def test_control_and_order(self):
        a = p.result(SHARE[2],SHARE[100],0,False)
        b = p.result(SHARE[2],SHARE[100],1,False)
        self.assertGreater(a["larger_drop_min_V"],Q(".212"))
        self.assertGreater(b["larger_drop_min_V"],Q(".312"))
        for row in (a,b):
            self.assertLess(row["oxygen_drop_min"],0)
            self.assertLess(row["remainder_drop_min"],0)
        self.assertGreater(b["ordered_oxygen_min"],Q(".18"))
        self.assertGreater(b["ordered_remainder_min"],Q(".069"))

    def test_mixture_attainment(self):
        # With equal contrasts the two within-group declines coincide.
        for k in (0,1,2):
            row=p.result(SHARE[2],SHARE[100],k,False)
            g=min(row["gap2_max"],row["gap100_max"])
            a,b = SHARE[2],SHARE[100]
            for delta in (0,1):
                expected = row["mean2_V"]+(delta-a)*g-row["mean100_V"]-(delta-b)*g
                self.assertEqual(expected,row["larger_drop_min_V"])

    def test_robustness(self):
        self.assertGreater(p.robustness(*map(Q,(".53",".57",".32",".36")))-Q(".05"),Q(".123"))
        with self.assertRaises(ValueError):
            p.robustness(Q(".3"),Q(".55"),Q(".34"),Q(".4"))

    def test_crosscheck(self):
        from crosscheck import check
        pdf = os.getenv("MARIE_PDF")
        check(Path(pdf) if pdf else None)

    def test_outputs(self):
        p.verify()

    @unittest.skipUnless(os.getenv("MARIE_PDF"),"optional path to original article")
    def test_original(self):
        verify_pdf(Path(os.environ["MARIE_PDF"]))


if __name__=="__main__":
    unittest.main()
