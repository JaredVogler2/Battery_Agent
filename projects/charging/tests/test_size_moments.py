"""Offline independent checks of C42 support, extrema and polynomial certificates."""
import csv
from fractions import Fraction as F
from itertools import product
from math import comb
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import size_moments as s


class SizeMoments(unittest.TestCase):
    def test_fractional_and_clipped(self):
        # A single channel maximizes K by placing 1/5 at 4 and 4/5 at 1.
        self.assertEqual(s.extrema([(1,4,1)]),(1,F(25,16)))
        two = [(1,2,F(1,2)),(3,4,F(1,2))]
        self.assertEqual(s.extrema(two),(F(26,25),F(34,25)))
        three = [(1,1,F(1,3)),(2,7,F(1,3)),(7,7,F(1,3))]
        c = F(50,8)
        self.assertEqual(s.extrema(three)[0],3*(50+c*c)/(8+c)**2)
        self.assertEqual(s.extrema([(x*37,y*37,p) for x,y,p in three]),s.extrema(three))
        with self.assertRaises(ValueError):
            s.extrema([(0,1,1)])
        with self.assertRaises(ValueError):
            s.extrema([(1,2,F(1,2))])

    def test_enumerate_common_laws(self):
        rows = s.intervals((1,2,3,5),(1,0,3,2),(2,2,1,0))
        bounds = [s.fraction_bounds(rows,k) for k in (1,2)]
        fixed = [s.reduce_support(rows,sign)[0] for sign in (-1,1)]
        ratios = [[],[]]
        values = [[],[],[]]
        for choices in product((0,1),repeat=len(rows)):
            for bucket,data in zip(values,[rows,*fixed]):
                moments = []
                for k in (1,2):
                    x = [r[j]**k for j,r in zip(choices,data)]
                    ma,mb = [sum(t*r[col] for r,t in zip(data,x)) for col in (2,3)]
                    moments.append(mb/ma)
                    if data is rows:
                        ratios[k-1].append(mb/ma)
                bucket.append(moments[1]/moments[0]**2)
        self.assertEqual(bounds,[(min(z),max(z)) for z in ratios])
        self.assertEqual(min(values[0]),min(values[1]))
        self.assertEqual(max(values[0]),max(values[2]))

    def test_tensor_bernstein(self):
        p = {(0,0):F(1,3),(1,2):F(-1,2),(4,1):F(2,5),(2,3):F(1,8)}
        grid = s.bernstein(p)
        def b(i,x):
            return comb(4,i)*x**i*(1-x)**(4-i)
        for x,y in product((F(0),F(2,7),F(1)),repeat=2):
            val = sum(grid[i][j]*b(i,x)*b(j,y) for i,j in product(range(5),repeat=2))
            self.assertEqual(val,s.evaluate(p,x,y))
        square = {(0,0):F(1,4),(0,1):F(-1),(0,2):F(1)}
        self.assertGreater(s.certify(s.bernstein(square)),1)
        square[0,0] -= F(1,100)
        with self.assertRaises(ArithmeticError):
            s.certify(s.bernstein(square))

    def test_moment_parameterization(self):
        rows = s.intervals((1,3),(1,2),(4,1))
        ma,mb,va,vb = s.polynomials(rows,[(0,True),(1,False)])
        x,y = F(1,3),F(3,4)
        (l,h,a,b),(u,v,c,d) = rows
        m = u+y*(v-u)
        for poly,i,j,n in [(ma,a,c,1),(mb,b,d,1),(va,a,c,2),(vb,b,d,2)]:
            self.assertEqual(s.evaluate(poly,x,y),i*((1-x)*l**n+x*h**n)+j*m**n)

    def test_released_certificates(self):
        with s.OUTPUT.open() as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows),5)
        for r in rows:
            q = F(r['K_B_exact'])/F(r['K_A_exact'])
            self.assertLessEqual(F(r['ratio_lower_exact']),q)
            self.assertGreaterEqual(F(r['ratio_upper_exact']),q)
            self.assertAlmostEqual(float(q),float(r['ratio']),places=11)
        fixed,lowest,highest,shared_min,shared_max = rows
        self.assertLess(float(lowest['ratio']),float(shared_min['ratio']))
        self.assertLess(float(shared_min['ratio']),float(fixed['ratio']))
        self.assertLess(float(fixed['ratio']),1)
        self.assertGreater(float(shared_max['ratio']),1)
        self.assertLess(float(shared_max['ratio']),float(highest['ratio']))
        self.assertEqual(F(shared_min['ratio_upper_exact'])-F(shared_min['ratio_lower_exact']),s.WIDTH)
        self.assertEqual(shared_max['ratio_upper_exact'],shared_max['ratio_lower_exact'])


if __name__=='__main__':
    unittest.main()
