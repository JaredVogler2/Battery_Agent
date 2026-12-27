"""Independent checks on C41 spherical step and two-time inferences."""
from decimal import Decimal as D, localcontext
import math
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import path_spread as p


class Spread(unittest.TestCase):
    def test_csv(self):
        p.run()

    def test_separate_series(self):
        with localcontext() as ctx:
            ctx.prec = 45
            pi = D('3.141592653589793238462643383279502884197169399')
            for time in ('.01','.1','.3','1'):
                for tau in ('.25','.5','1','1.5','2.25'):
                    y = pi**2*D(time)/D(tau)
                    x = 1-6/pi**2*sum((-y*(n*n)).exp()/(n*n) for n in range(1,101))
                    self.assertAlmostEqual(p.uptake(float(time),float(tau)),float(x),places=14)
        with self.assertRaises(ValueError):
            p.uptake(1e-12,1.)

    def test_drift_and_chord(self):
        for weights in ((.1,.7,.2),(.7,.2,.1),(.5,0,.5)):
            times = (.01,.03,.08,.12,.35,.7)
            a,b = .4,1.6
            def obs(t):
                return sum(w*p.uptake(t,r) for w,r in zip(weights,(a,.9,b)))
            for t,u in zip(times,times[1:]):
                x,y = obs(t),obs(u)
                self.assertLess(p.fitted(t,x,a,b),p.fitted(u,y,a,b))
                lo,hi = p.envelope(t,u,x,a,b)
                self.assertLessEqual(lo-1e-13,y)
                self.assertLess(y,hi)
                if not weights[1]:
                    self.assertAlmostEqual(lo,y,places=13)

    def test_fit_and_discrimination(self):
        a,b = .5,1.5
        x,y = [(p.uptake(t,a)+p.uptake(t,b))/2 for t in p.OBS]
        tau,d = p.separation(.1,.3,x,y,a,b)
        self.assertGreater(x-p.uptake(.1,.96),.014)
        self.assertGreater(p.uptake(.3,.96)-y,.014)
        self.assertAlmostEqual(x-p.uptake(.1,tau),d)
        self.assertAlmostEqual(p.uptake(.3,tau)-y,d)
        for i in range(101):
            k = a+i/100
            self.assertGreaterEqual(max(abs(p.uptake(.1,k)-x),abs(p.uptake(.3,k)-y)),d)
        single = [p.uptake(t,1) for t in p.OBS]
        self.assertAlmostEqual(p.separation(.1,.3,*single,a,b)[1],0)
        with self.assertRaises(ValueError):
            p.envelope(.3,.1,x,a,b)

    def test_moments(self):
        # Integrate each exponential exactly, independently of the zeta identities.
        for a,b in ((.5,1.5),(.25,2.25)):
            moments = [sum(3/(math.pi*n)**2*(x/(math.pi*n)**2)**k
                           for n in range(1,5001) for x in (a,b)) for k in (1,2)]
            self.assertAlmostEqual(moments[0],(a+b)/30,places=11)
            self.assertAlmostEqual(moments[1],(a*a+b*b)/315,places=11)
            ratio = .7*moments[1]/moments[0]**2
            self.assertAlmostEqual(ratio,2*(a*a+b*b)/(a+b)**2,places=10)

    def test_theta_and_scale(self):
        ys = [.06*1.1**i for i in range(70)]
        self.assertTrue(all(p.H(y)<p.H(z) for y,z in zip(ys,ys[1:])))
        for scale in (.01,1.,123.):
            self.assertAlmostEqual(p.uptake(.1*scale,scale),p.uptake(.1,1.))


if __name__=='__main__':
    unittest.main()
