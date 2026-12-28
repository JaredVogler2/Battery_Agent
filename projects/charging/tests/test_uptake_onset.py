"""Independent series, small-age limit and onset replay."""
import csv
from decimal import Decimal as D, localcontext
from fractions import Fraction as Q
from math import exp, fsum, pi, sqrt
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import uptake_onset as m

PI = D('3.1415926535897932384626433832795028841971693993751')


def exact(t):
    """Independent decimal summation for a unit time and its derivative."""
    n = 1
    f = s = D(0)
    while True:
        e = (-PI*PI*t*n*n).exp()
        f += e/(n*n)
        s += e
        if e<D('1e-46'):
            return 1-6*f/(PI*PI),6*s
        n += 1


def step_derivative(t):
    e = [exp(-pi*pi*t*n*n) for n in range(1,120)]
    f = 1-6/pi**2*fsum(x/n**2 for n,x in enumerate(e,1))
    return f,6*fsum(e)


class Onset(unittest.TestCase):
    def test_unit(self):
        with localcontext() as ctx:
            ctx.prec = 55
            for t in ('0.0002','0.003','0.015625','0.015626','0.12','1.3'):
                for z,(l,u) in zip(exact(D(t)),m.sphere(Q(t))):
                    self.assertTrue(l<=Q(z)<=u,(t,z,l,u))
        self.assertIsNone(m.sphere(Q(0))[1])
        self.assertRaises(ValueError,m.sphere,Q(-1))

    def test_witness(self):
        with localcontext() as ctx:
            ctx.prec = 42
            h = D('.00001')
            args = tuple(map(Q,m.proposal('mean_length',h)))
            self.assertRaises(ValueError,m.certify,'mean_length',Q(h),(args[1],)+args[1:])
            self.assertRaises(ArithmeticError,m.certify,'mean_length',Q(h),args[:5]+(Q(1),)+args[6:])
            self.assertRaises(TypeError,m.certify,'mean_length',float(h),args)
            # Negative control. The zero-age residual exceeds the budget.
            h = D('.0002')
            args = tuple(map(Q,m.proposal('mean_time',h)))
            with self.assertRaisesRegex(ArithmeticError,'cap too small'):
                m.certify('mean_time',Q(h),args)

    def test_asymptotic(self):
        with m.DELAY.open() as stream:
            base = {r['match']:r for r in csv.DictReader(stream)
                    if r['start']=='0' and r['finish']=='1'}
        with m.OUTPUT.open() as stream:
            rows = list(csv.DictReader(stream))
        for label,old in base.items():
            a,b = float(old['a']),float(old['b'])
            mu = (1/sqrt(a)+1/sqrt(b))/2
            r,g = float(old['rate']),float(old['gain'])
            nu = sqrt(r)*g
            x,y = float(old['time_1']),float(old['time_2'])
            # Absolute 3x3 minors of the level system at h=0.
            pts = [(0.,0.)]+[(F,t*r*fp) for t in (x,y,1.) for F,fp in [step_derivative(t*r)]]
            areas = []
            for i in range(4):
                (p,q),(u,v),(j,k) = pts[:i]+pts[i+1:]
                areas.append(abs((u-p)*(k-q)-(v-q)*(j-p)))
            factor = 3*areas[0]/sum(areas)*sqrt((mu*mu-nu*nu)/pi)
            small = next(row for row in rows if row['match']==label and Q(row['h'])==Q('1e-8'))
            d = float(old['tolerance_lower'])-float(small['tolerance_lower'])
            self.assertAlmostEqual(d/1e-4/factor,1,delta=.002)
            self.assertAlmostEqual(float(small['first'])/1e-8*(mu**2/nu**2-1),1,delta=.003)
            for key in ('known','unknown'):
                l,u = [v for v in rows if v['match']==label and v['kind'].startswith(key)]
                self.assertTrue(Q(l['tolerance_lower'])>Q(l['target'])>Q(u['tolerance_upper']))
                self.assertTrue(0<Q(u['h'])-Q(l['h'])<Q('2.1e-10'))

    def test_kernel(self):
        for i in range(-70,21):
            z = 10**(i/20)
            s = [exp(-z*n*n) for n in range(1,601)]
            a,b,c,d = [fsum(v*n**k for n,v in enumerate(s,1)) for k in (0,2,4,6)]
            self.assertGreater(b*b*c+a*b*d-2*a*c*c,0)

    def test_replay(self):
        m.run()


if __name__=='__main__':
    unittest.main()
