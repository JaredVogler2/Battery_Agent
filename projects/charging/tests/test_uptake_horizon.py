"""C45 independent series, short-time expansion, rescaling and certificate checks."""
import csv
from decimal import Decimal as D
from fractions import Fraction as Q
from math import exp, fsum, log, pi, sqrt
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
sys.path.insert(0,str(Path(__file__).resolve().parent))
import uptake_horizon as h
import short_uptake


def step(z):
    if not z:
        return 0.
    if z<.015:
        return 6*sqrt(z/pi**3)-3*z/pi**2
    return 1-6/pi**2*fsum(exp(-z*n*n)/(n*n) for n in range(1,81))


class HorizonTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with h.OUTPUT.open() as f:
            cls.rows = list(csv.DictReader(f))

    def test_margins_and_inversion(self):
        h.run()
        self.assertEqual(len(self.rows),84)
        for case in ('mean_time','mean_length'):
            groups = [[r for r in self.rows if r['match']==case and int(r['free_offset'])==k]
                      for k in range(2)]
            for group in groups:
                previous = Q(0)
                for row in sorted(group,key=lambda x:Q(x['horizon'])):
                    lo,hi = [Q(row['tolerance_'+w]) for w in ('lower','upper')]
                    self.assertLess(previous,lo)
                    self.assertLessEqual(lo,hi)
                    self.assertLessEqual(hi-lo,Q(3,10**18))
                    previous = hi
                goals = h.TARGETS[:2] if case=='mean_time' else h.TARGETS
                for goal in goals:
                    l,r = [x for x in group if x['target']==goal]
                    self.assertEqual(Q(r['horizon'])-Q(l['horizon']),Q(2,10**8))
                    self.assertLess(Q(l['tolerance_upper']),Q(goal))
                    self.assertGreater(Q(r['tolerance_lower']),Q(goal))
            known,free = [[r for r in g if r['kind']=='horizon'] for g in groups]
            for l,r in zip(known,free,strict=True):
                self.assertEqual(l['horizon'],r['horizon'])
                self.assertLess(Q(r['tolerance_upper']),Q(l['tolerance_lower']))

    def test_direct_series(self):
        for row in self.rows:
            a,b,T,r,g,o,d,x,y = [float(row[k]) for k in
                ('a','b','horizon','rate','gain','offset','trial_d','z1','z2')]
            def residual(z):
                return (step(z/a)+step(z/b))/2-g*step(z*r)-o
            self.assertTrue(1/b<r<1/a)
            self.assertEqual(o,int(row['free_offset'])*d)
            for z,sign in ((x,1),(y,-1),(T*pi*pi,1)):
                self.assertAlmostEqual(residual(z),sign*d,delta=2e-15)
            for i in range(101):
                self.assertLess(abs(residual(T*pi*pi*(i/100)**2)),d+2e-15)
            bound = exp(-pi*pi*T/b)/2
            full = float(h.CONTACTS[row['match'],int(row['free_offset'])].split()[-1])/2
            self.assertTrue(0<full-d/2<bound)

    def test_rescale_and_reject(self):
        row = self.rows[9]
        a,b,T,x,y,r,g,d = [Q(row[k]) for k in
                ('a','b','horizon','z1','z2','rate','gain','trial_d')]
        lo,hi = h.bounds(a,b,0,T,x,y,r,g,d)
        self.assertEqual((lo,hi),h.bounds(7*a,7*b,0,7*T,7*x,7*y,r/7,g,d))
        with self.assertRaises(ValueError):
            h.bounds(a,b,0,T,y,x,r,g,d)
        with self.assertRaises(ArithmeticError):
            h.bounds(a,b,0,T,x,y,r,g+Q(1,1000),d)

    def test_short_time_correction(self):
        # Scale out exp(-q), retain the fastest first image and integrate its
        # normalized Poisson remainder. This avoids subtracting close uptakes.
        for s in (sqrt(2)-1,.5):
            C = 1/(1-s)
            previous = 1.
            for q in (1000,10000,100000):
                def remainder(v):
                    # Four terms from Taylor expansion of (1+w*v²/q)^(-3/2)
                    # integrated against exp(-w). Error <= 60 / q^4.
                    u = v*v/q
                    return 1-1.5*u+3.75*u*u-13.125*u**3
                def W(v):
                    return (v**3*exp(-q*(1-v)*(1+v)/v**2)
                            *remainder(v)/remainder(1)) if v else 0
                y = 1-log(q/C)/(2*q)
                z = y-1/(2*q)
                e = .5*(z*(1-s)/(1-s*z))**2
                def err(v):
                    return W(v)-e*(2*((v-s*z)/(z*(1-s)))**2-1)
                low = min(err(s*z),-err(y),err(1))
                points = [i/100 for i in range(101)]+[1-i*(1-z)/100 for i in range(101)]
                high = max(abs(err(v)) for v in points)
                predicted = .5*(1-C*(1+log(q/C))/q)
                scaled = q*max(abs(predicted-x) for x in (low,high))
                self.assertLess(scaled,previous)
                previous = scaled
            self.assertLess(previous,.01)

    def test_full_short_time_exchange(self):
        # Direct high-precision subtraction in the original eigenfunction
        # series. No image expansion enters the fitted critical tolerance.
        original = {(r['a'],r['b'],int(r['free_offset']),D(r['horizon'])):r
                    for r in self.rows if r['kind']=='horizon'}
        matches = 0
        for case in short_uptake.CASES:
            known = {}
            for free in (False,True):
                previous = D(3)
                for q in short_uptake.Q_VALUES:
                    tol,ratio,corrected = short_uptake.fit(case,free,q)
                    key = (*case,int(free),D(case[0])/q)
                    if key in original:
                        row = original[key]
                        self.assertTrue(D(row['tolerance_lower'])<=tol<=D(row['tolerance_upper']))
                        matches += 1
                    if free:
                        self.assertLess(tol,known[q])
                    else:
                        known[q] = tol
                    # The scaled difference should approach zero if the
                    # expansion is correct through the constant / q term.
                    difference = q*abs(ratio-corrected)
                    self.assertTrue(0<corrected<ratio<1)
                    self.assertLess(difference,previous)
                    previous = difference
                    if q==320:
                        check = short_uptake.fit(case,free,q,extra=30)[0]
                        self.assertLess(abs(tol/check-1),D('1e-18'))
                self.assertLess(previous,D('.19'))
        self.assertEqual(matches,6)


if __name__=='__main__':
    unittest.main()
