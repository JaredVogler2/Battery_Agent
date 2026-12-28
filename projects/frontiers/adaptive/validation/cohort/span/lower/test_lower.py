"""Offline cross-checks for the delayed lower bound. Standard library only."""
from fractions import Fraction as F
import unittest

import chain as m


def partitions(n):
    if not n:
        yield ()
    for k in range(1,n+1):
        for tail in partitions(n-k):
            yield (k,)+tail


def backward(u,parts):
    """Required initial low for given high by *reverse* interval covering."""
    if not parts:
        return u-m.d
    def prior(y):
        return backward(y,parts[1:])
    intercept = prior(0)
    slope = prior(1)-intercept
    # At the right edge y, the rightmost required lead is Y(prior(y),y).
    # Solve X(prior(new),new) = this lead for the next edge to its left.
    for _ in range(parts[0]):
        lead = m.Y(intercept+slope*u,u)
        u = (lead+(1-m.B)*(intercept+m.D)+m.j)/(1-(1-m.B)*slope)
    return intercept+slope*u


def disjoint(v,u):
    """Two disjoint intervals a single action cannot hit simultaneously."""
    right = u-m.d
    x = m.X(v,v+m.d)
    z = (right + v + (x-m.Y(v,v+m.d))/m.A)/2
    assert v<z<right
    return [(m.Y(p,p+m.d),m.X(p,p+m.d)) for p in (v,z)]


class Lower(unittest.TestCase):
    def test_anchors_and_common_ends(self):
        past = list(m.old_data())
        self.assertEqual(len(past),6)
        q = F('.193316')
        self.assertEqual(m.start_floor(),q-F(1,12)-q*F(5,34))
        self.assertGreater(m.MIN_RETURN,F('.0677'))
        def band(t):
            low = max(z-max(0,s+alpha*z-t) for s,alpha,z,_ in past)
            high = min(z+max(0,t-s-alpha*z) for s,alpha,_,z in past)
            return low,high
        self.assertEqual(band(m.K),(m.a,m.b))
        # Direct physical feasibility for both exact equal-end constructions.
        for low in (m.a,F('.536'),F('.692'),F('.862'),F('.907')):
            for high in (low+m.d,m.b):
                for lead,sign in ((m.X(low,high),-1),(m.Y(low,high),1)):
                    s = sign*(high-low-m.D)
                    t = m.K+s
                    floor,cap = band(t)
                    q1,q2 = min(high,low+max(0,s)),max(low,high+min(0,s))
                    self.assertTrue(floor<=q1<=q2<=cap)
                    self.assertEqual(q2-q1,m.D)
                    self.assertGreaterEqual(s+lead+m.j+m.rho,m.E(low))
                    for delivered in (q1,q2):
                        # Constant demand and jitter can realize this end.
                        self.assertTrue(m.B*delivered<=s+lead+m.j<=m.A*delivered+2*m.j)

    def test_backward_batch(self):
        for n in range(1,5):
            for r in range(1,n+1):
                for high in (F('.8'),m.b):
                    z = min(backward(high,k) for k in partitions(n) if len(k)<=r)
                    self.assertEqual(m.oracle(n,r).inverse(high),z)

    def test_incompatible_third_choices(self):
        # At each end of the strengthened pieces verify a fixed quartet
        # of disjoint required windows. No optimization over a continuum.
        def quartet(v,u):
            def two_low(y):
                return backward(y,(2,))
            p0 = m.Y(two_low(u),u)
            k = two_low(0)
            p1 = m.X(v,(v-k)/(two_low(1)-k))
            self.assertLessEqual(p0,p1)
            w = p0+(1-m.B)*(v+m.D)+m.j
            z = p1-(m.j)+(1-m.A)*(u-m.D)
            pairs = disjoint(v,w)+disjoint(z,u)
            for (a,b),(c,d) in zip(pairs,pairs[1:]):
                self.assertTrue(a<=b<c<=d)
            for p in (p0,(p0+p1)/2,p1):
                self.assertGreaterEqual(p,m.X(v,w))
                self.assertLessEqual(p,m.Y(z,u))
        count = 0
        for k,l,r,extra,extension in m.PIECES:
            for x in (l,r):
                if extra:
                    c = m.H[4].at_X().inverse(x)
                    u = m.H[4](c)
                    quartet(m.H[3].inverse(u)+extra,u)
                    count += 1
                if extension:
                    self.assertEqual(k,2)
                    v = m.H[3].at_X().inverse(x)+extension
                    quartet(v,x+(1-m.B)*(v+m.D)+m.j)
                    count += 1
        self.assertEqual(count,6)

    def test_ledger(self):
        self.assertEqual(m.table(),(m.HERE/'bounds.csv').read_text())
        self.assertTrue(F('215.2425519705')<m.lower()<F('215.2425519706'))
        self.assertGreater(m.lower(),F(215))
        for k,l,r,q,t in m.PIECES:
            left,right = m.family(l,k,q,t),m.family(r,k,q,t)
            for j in range(1,5):
                w = F(j,5)
                central = m.family((1-w)*l+w*r,k,q,t)
                for name,v in central.items():
                    self.assertGreaterEqual(v,(1-w)*left[name]+w*right[name])


if __name__=='__main__':
    unittest.main()
