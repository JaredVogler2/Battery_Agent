"""C44 independent kernel, nuisance-fit and worst-error controls."""
import csv
from decimal import Decimal as D, localcontext
from fractions import Fraction as Q
from math import exp, fsum, pi, sqrt
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import uptake_amplitude as m


def unit(z):
    if z==0:
        return 0.
    if z<.02:
        return 6*sqrt(z/pi**3)-3*z/pi**2
    return 1-6/pi**2*fsum(exp(-z*n*n)/(n*n) for n in range(1,101))


def det(cols):
    (a,b,c),(d,e,f),(g,h,i) = cols
    return a*(e*i-h*f)-d*(b*i-h*c)+g*(b*f-e*c)


def solve(f,l,h):
    for _ in range(60):
        z = (l+h)/2
        if f(z)>0:
            l = z
        else:
            h = z
    return (l+h)/2


class AmplitudeTests(unittest.TestCase):
    def test_wronskian(self):
        # Direct series for S(log z) and its first four log derivatives.
        # This checks signs in both analytic regimes, including small z
        # where cancellation makes an ordinary float determinant unreliable.
        with localcontext() as ctx:
            ctx.prec = 90
            for z in map(D,('.1','.25','.5','1','1.59','1.6','1.61','2','5','12')):
                h = [D(0)]*5
                for n in range(1,80):
                    u = z*n*n
                    t = (-u).exp()
                    pol = [1,-u,u*u-u,-u**3+3*u*u-u,u**4-6*u**3+7*u*u-u]
                    h = [p+q*t for p,q in zip(h,pol)]
                self.assertLess(h[0]*h[2]-h[1]*h[1],0)
                self.assertLess(det([h[j:j+3] for j in range(3)]),0)

    def test_disjoint_intervals(self):
        # The same determinant sign applies to cumulative and interval data.
        for starts,ends in [((0,0,0),(.5,1,4)),((0,.4,1),(.25,1,4)),
                            ((.2,.6,2),(.6,2,4))]:
            columns = [[unit(r*h)-unit(r*l) for l,h in zip(starts,ends)]
                       for r in (.5,1,2)]
            self.assertLess(det(columns),0)
            mixture = [sum(w*z for w,z in zip((.1,.6,.3),row)) for row in zip(*columns)]
            def value(i,r):
                return unit(r*ends[i])-unit(r*starts[i])
            r = solve(lambda s:value(1,s)/value(0,s)-mixture[1]/mixture[0],.5,2)
            g = mixture[0]/value(0,r)
            self.assertGreater(mixture[2],g*value(2,r))

    def test_pair_and_triple(self):
        a,b = Q(1,2),Q(3,2)
        x,y,z = Q(1,4),Q(1),Q(3)
        pairs = [m.pair(a,b,t,u) for t,u in ((x,y),(x,z),(y,z))]
        rates,gains = zip(*pairs)
        self.assertTrue(rates[0]>rates[1]>rates[2])
        self.assertTrue(.933<gains[0]<gains[1]<gains[2]<1)
        def mix(t):
            return (unit(float(t/a))+unit(float(t/b)))/2
        for (r,g),(l,h) in zip(pairs,((x,y),(x,z),(y,z))):
            for t in (l,h):
                self.assertAlmostEqual(mix(t),float(g)*unit(float(t*r)),places=12)
        # Unknown offset and gain allow interpolation at any three points.
        r = solve(lambda s:(unit(3*s)-unit(s))/(unit(s)-unit(.25*s))-
                  (mix(z)-mix(y))/(mix(y)-mix(x)),.5,2)
        g = (mix(y)-mix(x))/(unit(r)-unit(.25*r))
        offset = mix(x)-g*unit(.25*r)
        self.assertAlmostEqual(offset+g*unit(3*r),mix(z),places=12)

    def test_early_horizon(self):
        for a,b in ((Q(1,2),Q(3,2)),(Q(1,4),Q(9,4))):
            mu = (1/sqrt(a)+1/sqrt(b))/2
            v = float((1/a+1/b)/2)
            bound = float(m.early(a,Q(1,20)))
            for t in (.01,.02,.03,.04,.05):
                z = pi*pi*t
                mix = (unit(z/float(a))+unit(z/float(b)))/2
                error = mix-mu*mu/v*unit(z*(v/mu)**2)
                self.assertLessEqual(abs(error),bound+1e-14)

    def test_global_and_bad_witness(self):
        m.run()
        with m.OUTPUT.open() as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows),4)
        for row in rows:
            a,b,r,g,o = [float(row[k]) for k in ('a','b','rate','gain','offset')]
            low,high = [float(row['optimal_'+k]) for k in ('lower','upper')]
            self.assertGreater(low,float(row['C43_plus_upper']))
            self.assertGreater(float(row['C43_plus_lower']),float(row['C41_plus_upper']))
            for z in [0,float(row['z1']),float(row['z2']),80]+[10**(j/25) for j in range(-100,51)]:
                value = (unit(z/a)+unit(z/b))/2-o-g*unit(z*r)
                self.assertLess(abs(value),2*high)
            self.assertLess(high-low,2e-10)
        with self.assertRaises(ArithmeticError):
            m.global_check(Q(1,2),Q(3,2),0,Q('.25'),Q(2),Q(1),Q('.02'))


if __name__=='__main__':
    unittest.main()
