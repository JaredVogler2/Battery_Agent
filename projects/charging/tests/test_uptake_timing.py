"""C43 independent series controls and checks of the rational certificates."""
import csv
from decimal import Decimal, localcontext
from fractions import Fraction as Q
from math import exp, fsum, pi, sqrt
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import path_spread as old
import uptake_timing as new


def direct(z):
    return fsum(exp(-z*n*n)/(n*n) for n in range(1,2+int(sqrt(70/z))))


def balanced(c,v,a,b):
    # Work in deficits to avoid cancellation at saturation.
    x,y = c*v,v
    early = (direct(x/a)+direct(x/b))/2
    late = (direct(y/a)+direct(y/b))/2
    l,h = 1/b,1/a
    for _ in range(55):
        r = (l+h)/2
        if direct(r*x)+direct(r*y)>early+late:
            l = r
        else:
            h = r
    return late-direct(r*y)


def reference(t,u,a,b,scale):
    lo,hi = a*scale,b*scale
    def mixture(t):
        return (old.uptake(t,lo)+old.uptake(t,hi))/2
    return old.separation(t,u,mixture(t),mixture(u),lo,hi)[1]/2


class UptakeTiming(unittest.TestCase):
    def test_independent_scale_sweep(self):
        # This numerical check is separate from the continuous proof.
        with new.OUTPUT.open() as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows),8)
        for row in rows:
            a,b = float(row['a']),float(row['b'])
            k = int(row['scale_max'])
            x,y = float(row['z1'])/pi**2,float(row['z2'])/pi**2
            for t,u,stem in ((x,y,'tolerance'),(.1,.3,'C41')):
                value = min(reference(t,u,a,b,k**(j/16)) for j in range(17))
                self.assertGreater(value,float(row[stem+'_lower']))
                self.assertLess(value,float(row[stem+'_upper']))
            self.assertGreater(float(row['tolerance_lower']),float(row['C41_upper']))
            self.assertLess(float(row['tolerance_upper'])-float(row['tolerance_lower']),1e-9)

    def test_convex_line_bounds(self):
        with localcontext() as ctx:
            ctx.prec = 68
            def dec(x):
                return Decimal(x.numerator)/x.denominator
            for u,v in [(Q(1,10),Q(1,5)),(Q(2),Q(1,2)),(Q(1),Q(1))]:
                left,right = new.limits(u,v)
                for j in range(9):
                    p = Q(j,8)
                    x = dec(u+p*(v-u))
                    ref = sum((-(n*n)*x).exp()/(n*n) for n in range(1,101))
                    l,h = [dec(a+p*(b-a))/new.SCALE for a,b in zip(left,right)]
                    self.assertLessEqual(l,ref)
                    self.assertGreaterEqual(h,ref)

    def test_impossible_certificate(self):
        a,b = Q(1,2),Q(3,2)
        with self.assertRaises(ArithmeticError):
            new.lower(a,b,1,Q('0.26875'),Q('2.561'),Q('0.04'))
        with self.assertRaises(ArithmeticError):
            new.upper(a,b,1,Q('1.090823495352'),Q(0),Q(0),Q('0.03'))
        with self.assertRaises(ValueError):
            new.upper(a,b,4,Q(1),Q(1,4),Q(-1),Q(1,10))
        with self.assertRaises(ValueError):
            new.lower(a,b,4,Q(1),Q(1),Q(1,10))

    def test_asymptotic_coefficients(self):
        c = (sqrt(2)-1)**2
        shape = lambda r:sqrt(r)*(1-sqrt(r))/(1+sqrt(r))
        self.assertAlmostEqual(shape(c),c)
        self.assertTrue(all(shape(j/100)<=c for j in range(101)))
        for a,b in ((.5,1.5),(.25,2.25)):
            variance = (1/sqrt(a)-1/sqrt(b))**2/4
            v = 1e-5
            self.assertAlmostEqual(balanced(c,v,a,b)/(.5*variance*c*v),1,delta=.01)
            v = 45*b
            expected = (.5-.5**(1/c))*exp(-v/b)
            self.assertAlmostEqual(balanced(c,v,a,b)/expected,1,delta=1e-5)

    def test_replay(self):
        new.run()


if __name__=='__main__':
    unittest.main()
