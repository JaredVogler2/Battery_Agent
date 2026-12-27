"""C40 offline controls. No workbook needed."""
import csv
from decimal import Decimal, localcontext
from fractions import Fraction as F
from math import exp, fsum
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import diffusivity_bins as d


def series(z):
    return fsum(exp(-z*n*n)/(n*n) for n in range(1,301))


class DiffusivityBins(unittest.TestCase):
    def setUp(self):
        self.data = d.bins((1,2,4,8),(1,1,4,1),(3,2,2,0))

    def test_sharp_equal_threshold(self):
        self.assertEqual(d.equal_threshold(self.data),F(1,2))
        d.counterexample(self.data,F(51,100),F(1),F(640))
        with self.assertRaises(ArithmeticError):
            d.counterexample(self.data,F(1,2),F(1),F(640))
        with self.assertRaises(ValueError):
            d.equal_threshold(d.bins((1,2),(1,0),(0,1)))
        # Tails alone do not suffice if the reciprocal order fails.
        with self.assertRaises(ArithmeticError):
            d.equal_threshold(d.bins((1,2,4),(1,3,1),(3,2,0)))

    def test_combination(self):
        # Enumerate feasible discretizations of within-bin distributions.
        for r in (1,1.1,2,4):
            for a,b in ((1,1),(1,2),(3,1),(1,0),(0,1)):
                z = [.1,.4,1,2,4]
                A = [a*series(x) for x in z]
                B = [b*series(r*x) for x in z]
                eta = F(1,3)
                expected = min((2*(u-v)+x-y)/3 for u,v in zip(A,B) for x in A for y in B)
                result = d.combine(A[-1],A[0],B[-1],B[0],eta)/3
                self.assertAlmostEqual(result,expected,places=13)
        # For slower B an interior minimum is possible.
        def h(z):
            return series(z)-series(z/2)
        self.assertLess(h(1),min(h(.1),h(4)))
        with self.assertRaises(ValueError):
            d.counterexample(self.data,F(0),F(1,2),F(10))

    def test_scaled_exponentials(self):
        with localcontext() as ctx:
            ctx.prec = 75
            for k,b,s in [(2,1,1),(1,1,40000),(1,0,2),(5,2,30)]:
                lo,hi,down,up = d.modes(F(k),F(b),F(s))
                factors = [(n,Decimal(-(k*n*n-b)*s).exp()) for n in range(1,81)]
                ref = sum(z/(n*n) for n,z in factors)
                slope = sum(z*(k*n*n-b)/(n*n) for n,z in factors)
                self.assertLessEqual(Decimal(lo)/d.SCALE,ref)
                self.assertGreaterEqual(Decimal(hi)/d.SCALE,ref)
                self.assertLessEqual(Decimal(down)/d.SCALE,slope)
                self.assertLess(abs(Decimal(up)/d.SCALE-slope),Decimal('1e-22'))

    def test_interval_proof(self):
        count,h = d.certify(self.data,F(1),F(16))
        self.assertGreater(count,1)
        self.assertGreaterEqual(h,16384)
        for length in (.1,.4,1,2,4):
            self.assertGreater(d.gap(self.data,F(1),F(16),length),0)
        with self.assertRaises(ArithmeticError):
            d.certify(self.data,F(1),F(101,100))

    def test_aggregates(self):
        with d.OUTPUT.open() as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows),8)
        self.assertEqual(F(rows[1]['tv_exact']),F(10001,67500))
        with d.ch.OUTPUT.open() as f:
            c38 = next(r for r in csv.DictReader(f) if float(r['length_um'])==1)
        for row in rows:
            eta = float(F(row['tv_exact']))
            value = (1-eta)*float(c38['reported_shared'])+eta*float(c38['reported_separate'])
            self.assertAlmostEqual(value,float(row['gap_equal_1um']),delta=1e-11)
            self.assertGreater(float(row['gap_upper_1um']),0)
        for row in rows[2:]:
            self.assertEqual(F(row['ratio_upper'])-F(row['ratio_lower']),d.WIDTH)
            self.assertLess(float(row['gap_lower_witness']),0)
        for a,b in zip(rows[1:],rows[2:]):
            self.assertLess(float(a['ratio_upper']),float(b['ratio_lower']))


if __name__=='__main__':
    unittest.main()
