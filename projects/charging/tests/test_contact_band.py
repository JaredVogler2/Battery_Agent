"""Independent evaluations of the contact test polynomials and both counterexamples."""
from fractions import Fraction as Q
from math import prod
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import contact_band as cb


def evaluate(p,x):
    out=0
    for v in p[::-1]:
        out=out*x+v
    return out


def direct(rule,z,t,u):
    """Form the kernel numerically at rational t,u without polynomial products."""
    terms=cb.contrast()
    fset={f for d,f,arm in terms}|{cb.H,rule.low}
    r=cb.H
    m=rule.extra
    def den(s):
        return (s+r)*prod(s*s+f*f for f in fset)
    A=B1=B2=C0=C1=C2=K=Q(0)
    for d,f,arm in terms:
        v=f*z if arm else f
        P=f*f/((t*t+f*f)*(u*u+f*f))
        K+=d*P*(f*f+t*u)
        C0+=d
        C1+=d*f*f/(t*t+f*f)
        C2+=d*f*f/(u*u+f*f)
        A+=d*v*v
        B1+=d*v*t*f/(t*t+f*f)
        B2+=d*v*u*f/(u*u+f*f)
    def aux(s,C):
        L=rule.low
        h=((r*r+rule.rate*s)/(s*s+r*r)-(1+m)*L*L/(s*s+L*L)
           +rule.price*s*s/(s*s+L*L))/m
        return h,-C-C0*h/2-(rule.beta1 if z else rule.beta0)*(
            r+3*rule.price*s/(2*m))/(s+r)
    h1,g1=aux(t,C1)
    h2,g2=aux(u,C2)
    return g1*den(t), (K-B1*B2/A-h1*g2-h2*g1)*den(t)*den(u)


class ContactBand(unittest.TestCase):
    def test_polynomial(self):
        for rule in cb.CASES+cb.STRENGTH:
            for z in (Q(0),Q(1,20)):
                g,N=cb.kernel(rule,z)
                for t,u in ((Q(0),Q(0)),(Q(1,80),Q(3,5)),(Q(14),Q(1001))):
                    a,b=direct(rule,z,t,u)
                    self.assertEqual(a,evaluate(g,t))
                    self.assertEqual(b,evaluate([evaluate(row,u) for row in N],t))

    def test_interval_maps(self):
        p=[41,23,-17,-28,6,19,-12,68,31]
        d=len(p)-1
        z=Q(59,11)
        for T in (0,10,100):
            v=cb.transform(p,T)
            scale=50*T+z if T else 50
            x=(z*T if T else z)/scale
            self.assertEqual(evaluate(v,z),evaluate(p,x)*scale**d)
        l,r=cb.split(p)
        self.assertEqual(evaluate(l,z),evaluate(p,z/(2+z))*(2+z)**d)
        self.assertEqual(evaluate(r,z),evaluate(p,1+2*z))

    def test_refuse_nonnegative(self):
        for M in ([[0]],[[1,0],[0,-1]],[[-1,3,-1]],[[-1,-2],[-3,0]]):
            with self.assertRaises(ArithmeticError):
                cb.negative(M)
        with self.assertRaises(ValueError):
            cb.negative([[-1]],Q(1,2))
        with self.assertRaises(ValueError):
            cb.contrast(weights=[1,1,-1])
        with self.assertRaises(ValueError):
            cb.verify_fit(1,20,1,1,())

    def test_feasible_and_hidden(self):
        for name,x,r,gx,gy,modes in cb.witnesses():
            cb.verify_fit(x,r,gx,gy,modes)
            for rule in cb.CASES+cb.STRENGTH:
                L=rule.low
                j,h=cb.values(cb.H,modes)
                w,_=cb.values(L,modes)
                if rule.price:
                    if r>=20:
                        total=1+sum(q for t,q in modes)
                        self.assertGreater((j+rule.price*(total-w))/w,1+rule.extra)
                    continue
                if name=='C75' or (name.startswith('fast') and not rule.top):
                    self.assertGreater((j+rule.rate*h)/w,1+rule.extra)
            if name!='C75':
                cb.verify_fit(x,r,gx,gy,modes,Q('.048'))
            m=cb.values(Q(1,1000),modes)[0]
            j,h=cb.values(cb.H,modes)
            if name=='C75':
                self.assertTrue(Q('7.192')<j/m<Q('7.193'))
                self.assertTrue(Q('7.309')<(j+3*h)/m<Q('7.310'))
            if name.startswith('fast'):
                self.assertLess(j/m,Q('1.0013'))
                self.assertGreater(h/m,12)
                self.assertEqual(x+sum(w/t for t,w in modes),15)
                self.assertEqual(x*r+sum(w/t for t,w in modes),54)

    def test_all_certificates(self):
        cb.verify()


if __name__=='__main__':
    unittest.main()
