"""C49 checks independent of the rational sphere and derivative enclosures."""
from fractions import Fraction as Q
from functools import lru_cache
from math import ceil, exp, fsum, inf, pi, sqrt
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import uptake_five as m


def uptake(t):
    """Direct eigenfunction sum. The deficit tail is below exp(-45)."""
    if not t:
        return 0.
    z = pi*pi*t
    upper = ceil(sqrt(45/z))
    return 1-6/pi**2*fsum(exp(-z*n*n)/(n*n) for n in range(1,upper+1))


@lru_cache(maxsize=8192)
def reference(t):
    return (uptake(t/.5)+uptake(t/1.5))/2


def residual(t,h,parameters):
    o,g,r,b = parameters
    return reference(t+h)-o-g*uptake(r*(t+b))


def speed(t):
    z = pi*pi*t
    return 6*fsum(exp(-z*n*n) for n in range(1,ceil(sqrt(55/z))+1))


def age_slope(t,h,trial,slopes):
    _,g,r,b = trial
    do,dg,dr,db = map(float,slopes)
    if t+b==0 and db>0:
        return -inf  # one-sided slope at the hinge and first observation
    rate = (speed((t+h)/.5)/.5+speed((t+h)/1.5)/1.5)/2
    u = r*(t+b)
    return rate-do-dg*uptake(u)-g*speed(u)*(dr*(t+b)+r*db)


def affine(base,slopes,delta):
    return tuple(p+s*delta for p,s in zip(base,slopes,strict=True))


class FiveTests(unittest.TestCase):
    def test_replay_and_defects(self):
        m.run()  # Rebuild all certificates and compare the checked-in bytes.
        self.assertLess(m.CAP,m.LOWER)
        with self.assertRaises(ArithmeticError):
            m.upper(m.MAIN,m.CAP)
        with self.assertRaises(ValueError):
            m.upper((*m.MAIN[:3],-m.H),m.UPPER)
        with patch.object(m,'MAIN',(m.MAIN[0]+Q(1,10000),*m.MAIN[1:])):
            with self.assertRaises(ArithmeticError):
                m.lower()
        with self.assertRaises(ArithmeticError):
            m.upper(tuple(map(Q,m.OUTSIDE[0].split())),m.CAP,1)

    def test_dense_full_and_omitted_intervals(self):
        self.assertEqual((m.H,m.LABEL),(Q(1,5000),'mean_time'))
        edges = tuple(map(float,m.EDGES))
        full = tuple(map(float,m.MAIN))
        outside = [tuple(float(Q(s)) for s in row.split()) for row in m.OUTSIDE]
        self.assertEqual(len(outside),5)
        for omit,trial in enumerate([*outside,full]):
            cap = float(m.UPPER if omit==5 else m.CAP)
            o,g,r,b = trial
            self.assertTrue(0<=b<=float(m.H) and g>0 and r>0)
            for i,(left,right) in enumerate(zip(edges,edges[1:])):
                # Each omitted region contains a contact where its trial fails.
                contact = float(m.TIMES[i])
                self.assertTrue(left<=contact<=right)
                err = lambda t: abs(residual(t,float(m.H),trial))
                if i==omit:
                    self.assertGreater(err(contact),cap)
                    continue
                points = [left+(right-left)*j/1024 for j in range(1025)]
                points.extend([contact,*(float(t) for t in m.FOUR if left<=float(t)<=right)])
                self.assertLess(max(map(err,points)),cap)

    def check_age_segment(self,times,signs,start,stop,base,slopes,threshold):
        if len(slopes)==3:
            slopes = (*slopes,Q(0))
        last = None
        for j in range(65):
            h = start+(stop-start)*j/64
            trial = affine(base,slopes,h-stop)
            self.assertTrue(trial[1]>0 and trial[2]>0 and 0<=trial[3]<=m.H)
            parameters = tuple(map(float,trial))
            signed = [s*residual(float(t),float(h),parameters) for t,s in zip(times,signs)]
            self.assertGreater(min(signed),float(threshold))
            for t,sign in zip(times,signs,strict=True):
                d = age_slope(float(t),float(h),parameters,slopes)
                self.assertLess(sign*d,0)
            if last:
                self.assertTrue(all(x>y for x,y in zip(last,signed)))
            last = signed

    def test_hinge_and_age_signs(self):
        hinge = m.H-m.MAIN[3]/m.RIGHT[3]
        self.assertTrue(0<hinge<m.H)
        at_switch = affine(m.MAIN,m.RIGHT,hinge-m.H)
        self.assertEqual(at_switch[3],0)
        signs = (1,-1,1,-1,1)
        self.check_age_segment(m.TIMES,signs,hinge,m.H,m.MAIN,m.RIGHT,m.LOWER)
        # Left of the hinge the zero-age fit only needs the four later signs.
        self.check_age_segment(m.TIMES[1:],signs[1:],Q(0),hinge,at_switch,m.LEFT,m.LOWER)
        first = tuple(map(Q,m.OUTSIDE[0].split()))
        self.assertEqual(first[3],0)
        self.check_age_segment(m.FOUR,signs[1:],Q(0),m.H,first,m.FOUR_SLOPES,m.FLOOR)


if __name__=='__main__':
    unittest.main()
