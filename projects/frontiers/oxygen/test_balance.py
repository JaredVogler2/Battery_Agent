"""Offline numerical and exact checks, and optional recovery of the plotted points."""
import os
from pathlib import Path
import sys
import unittest
from fractions import Fraction as Q

import numpy as np
from scipy.optimize import linprog

sys.path.insert(0, str(Path(__file__).resolve().parent))
import balance
import extract


def minimum_box(values, up, down, f, widths, fixed):
    """Independent LP in absolute true intensity coordinates and the shared radius."""
    eye = np.eye(6)
    radius = eye[-1]
    constraints = []
    for i, (point, rise, fall) in enumerate(zip(values,up,down,strict=True)):
        if fixed and i in (0,4):
            rise,fall = 0,0
        constraints.extend(((eye[i]-float(rise)*radius,float(point)),
                            (-eye[i]-float(fall)*radius,-float(point))))
    for i,w in enumerate(widths):
        interval = eye[i]-eye[i+1]
        constraints.append((-interval,0))
        constraints.append((float(f)*interval-float(w)*(eye[0]-eye[4]),0))
    # Signals 0 and 4 remain separated by much more than 1 a.u. in all solutions.
    constraints.append((eye[4]-eye[0],-1))
    A,b = zip(*constraints)
    result = linprog(radius,A_ub=A,b_ub=b,method="highs")
    if not result.success:
        raise AssertionError(result.message)
    return result.fun


class Oxygen(unittest.TestCase):
    def test_replay(self):
        balance.verify()
        self.assertEqual(len(list(balance.rows())),74)

    def test_central_balances(self):
        for cycle,share in balance.SHARE.items():
            centers,_,_,x = balance.read(cycle)
            allocated = balance.allocation(centers,share)
            self.assertEqual(sum(allocated),share)
            self.assertEqual(sum(x),1)
            if cycle==2:
                self.assertTrue(all(0<=a<=min(b,Q(1,4)) for a,b in zip(allocated,x)))
            else:
                self.assertGreater(allocated[1],x[1])
                self.assertAlmostEqual(float(allocated[1]),.320041641,9)
                self.assertLess(max(allocated[2:]),0)

    def test_gain_and_baseline(self):
        centers,_,_,_ = balance.read(100)
        original = balance.allocation(centers,Q(".34"))
        self.assertEqual(balance.allocation([4*v+35 for v in centers],Q(".34")),original)
        with self.assertRaises(ValueError):
            balance.allocation([1]*5,Q(".34"))

    def test_witness_and_independent_program(self):
        for cycle,f in balance.SHARE.items():
            y,u,d,x = balance.read(cycle)
            for width in [balance.QUARTERS,x]:
                for share in (f-Q(".005"),f,f+Q(".005")):
                    for fixed in (False, True):
                        k,v = balance.fit(y,u,d,share,width,fixed)
                        self.assertAlmostEqual(float(k),minimum_box(y,u,d,share,width,fixed),9)
                        self.assertLess(k,1)
                        if cycle == 100:
                            self.assertEqual(balance.allocation(v,share)[1],width[1])
                            self.assertGreater(k,0)
                        else:
                            self.assertEqual(k,0)

    def test_design(self):
        for case in ("nominal","wider_lower_share"):
            possible = [row["remeasure"] for name,row in balance.rows()
                        if name=="precision" and row["case"]==case and
                        row["calibration"]=="fixed_total_share" and
                        row["critical_scale"]>Q(1,4) and row["remeasure"].count("+")<=1]
            self.assertEqual(possible,["HD+FD"])
            single = [row["remeasure"] for name,row in balance.rows()
                       if name=="precision" and row["case"]==case and
                       row["calibration"]=="fixed_conversion" and
                       row["critical_scale"]>Q(1,4) and "+" not in row["remeasure"]]
            self.assertEqual(single,["HD"])

    def test_perturbed_coordinates(self):
        rows = [r for name,r in balance.rows() if name=="sensitivity" and r["cycle"]==100]
        self.assertTrue(all(row["excess_lower"]>Q(".05") for row in rows))

    @unittest.skipUnless(os.getenv("MARIE_PDF"), "set MARIE_PDF for original vector paths")
    def test_primary_source(self):
        extract.verify(Path(os.environ["MARIE_PDF"]))


if __name__=="__main__":
    unittest.main()
