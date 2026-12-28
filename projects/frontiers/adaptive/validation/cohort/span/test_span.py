"""Run with python3 -B test_span.py. Only the standard library is needed."""
import unittest
from fractions import Fraction as F
from itertools import product
import span_lower as m
import span_upper as p
import span_replay as replay


def feasible(rows):
    """Exact Fourier–Motzkin. Tuples mean affine >=0 or >0 if strict."""
    while True:
        compact={}
        for v,strict in rows:
            norm=next((abs(t) for t in v[:-1] if t),None)
            if norm is None:
                if v[-1]<0 or (strict and v[-1]==0):
                    return False
            else:
                key=tuple(F(t,norm) for t in v)
                compact[key]=compact.get(key,False) or strict
        if not compact:
            return True
        rows=list(compact.items())
        def cost(i):
            return sum(v[i]>0 for v,_ in rows)*sum(v[i]<0 for v,_ in rows)
        i=min(range(len(rows[0][0])-1),key=cost)
        nxt=[(v[:i]+v[i+1:],s) for v,s in rows if v[i]==0]
        for a,t in rows:
            if a[i]<=0:
                continue
            for b,u in rows:
                if b[i]<0:
                    w=tuple(a[i]*y-b[i]*x for x,y in zip(a,b))
                    nxt.append((w[:i]+w[i+1:],t or u))
        rows=nxt


def possible(L,after,late):
    """Seek one shared report of a forbidden pair using only physical bounds.

    Variable order is low and high delivered Ah, corresponding end times
    in scaled coordinates, trimmed low and high targets, and nominal lead.
    The instrument can take any hidden current and apply any allowed jitter.
    """
    M,H=L.m,L.h
    rows=[]
    def add(*v,strict=False):
        rows.append((v,strict))
    add(0,0,0,0,-1,M,0,H,strict=True)
    add(0,0,0,0,1,0,0,-p.a)
    add(0,0,0,0,0,-1,0,p.b)
    add(0,0,0,0,0,1,0,-p.a-p.d)
    # Nominal lead interval Y(L(y),y) to X(L(y),y).
    add(0,0,0,0,0,1-p.A-M,1,-H-p.j-(1-p.A)*p.D)
    add(0,0,0,0,0,1-(1-p.B)*M,-1,-(1-p.B)*(H+p.D)-p.j)
    add(-p.B,0,1,0,0,0,1,p.j)
    add(p.A,0,-1,0,0,0,-1,p.j)
    add(0,-p.B,0,1,0,0,1,p.j)
    add(0,p.A,0,-1,0,0,-1,p.j)
    for sign in (-1,1):
        add(sign,-sign,0,0,0,0,0,p.D)
        add(0,0,sign,-sign,0,0,0,2*p.eta)
    add(0,0,1 if after else -1,0,0,0,0,0)
    add(0,0,0,1 if late else -1,0,0,0,0)
    # Necessary monotone Lipschitz bounds.
    add(-1,0,int(after),0,1,0,0,0)
    add(0,1,0,-int(not late),0,-1,0,0)
    return feasible(rows)


class Bounds(unittest.TestCase):
    def test_lab_margins(self):
        import margin as mclock
        self.assertEqual(mclock.plan(0,0),p.GAPS)
        self.assertEqual(mclock.plan(60,10,60),(5460,5520,5460))
        self.assertEqual(mclock.plan(60,10),(5443,5501,5426))
        self.assertEqual(mclock.reserve(mclock.plan(60,10,60),60,10),p.GAPS)
        self.assertTrue(F("8.77")<(mclock.slack(replay.MINUTE)-10)/2<F("8.79"))
        with self.assertRaises(ValueError):
            mclock.reserve(replay.MINUTE,9,10)
        for grid in (0,-1,60):
            with self.assertRaises(ValueError):
                mclock.allocate(15980,grid)
        mclock.replay()

    def test_best_reserve(self):
        from margin import allocate,slack
        for grid,n in ((1,15980),(60,16080)):
            for i in range(8):
                budget=n+i*grid
                z=allocate(budget,grid)
                candidates=[(a,b,budget-a-b)
                            for a in range(((p.GAPS[0]+grid-1)//grid)*grid,z[0]+(i+1)*grid,grid)
                            for b in range(((p.GAPS[1]+grid-1)//grid)*grid,z[1]+(i+1)*grid,grid)]
                self.assertEqual(sum(z),budget)
                self.assertEqual(slack(z),max(map(slack,candidates)))
    def test_ordered_slots(self):
        for k in (1,2,3):
            low,high=m.slots(k)
            G=m.oracle(5-k,2)
            self.assertTrue(all(t<u for t,u in zip(low,high)))
            # Greedy leftward placement on a continuous family using
            # direct endpoint inequalities. Check every junction.
            v=G.inverse(m.b)
            for lead in reversed(low):
                self.assertEqual(m.Y(v,G(v)),lead)
                v=(lead+m.j+(1-m.B)*m.D-G.h)/(G.m-1+m.B)
            self.assertLessEqual(v,m.C)
            self.assertEqual(m.X(m.C,G(m.C)),high[0])
        self.assertIsNone(m.slots(4))
        self.assertIsNone(m.slots(5))

    def test_adaptive_majorants(self):
        # Any first-group choice followed by the affine majorant lies
        # below its predecessor throughout the interval.
        for n in range(1,6):
            for rounds in range(1,5):
                parent=m.oracle(n,rounds)
                for k in range(1,n+1):
                    child=m.oracle(n-k,rounds-1)
                    for z in (m.a,m.b-m.d):
                        self.assertGreaterEqual(parent(z),child(child.advance(z,k)))

    def test_branches(self):
        rows=list(m.cases())
        self.assertEqual(len(rows),8)
        self.assertEqual(sum((r[-1] or 0)>0 for r in rows),3)
        self.assertGreater(min(r[-2] for r in rows)*120,F("189.15"))
        self.assertGreater(m.lower()*120,F("196.82803"))
        self.assertLess(m.lower()*120,F("196.82804"))
        self.assertLess((m.FIRST_MAX+m.j)*120,330-200)

    def test_all_report_polygons(self):
        for L in p.AFTER:
            for i,h in product((True,False),repeat=2):
                self.assertFalse(possible(L,i,h))
        self.assertTrue(feasible([((1,0),False),((-1,0),False)]))
        self.assertFalse(feasible([((1,0),False),((-1,0),True)]))

    def test_margins(self):
        gaps=p.minima()
        self.assertEqual(p.certificate(gaps),0)
        self.assertEqual(tuple(-(-x//1) for x in gaps),p.GAPS)
        self.assertGreater(p.certificate(),F(".0000569"))
        self.assertGreater(p.certificate(replay.MINUTE),F(".0028"))
        for i in range(3):
            short=list(p.GAPS)
            short[i]-=1
            with self.assertRaises(ArithmeticError):
                p.certificate(short)

    def test_dormant_receipt(self):
        # Keeping the first deadline after a lower upper observation
        # loses the analytic certificate for these particular leads.
        (x,z),mid,_=p.first()
        L=p.AFTER[0]
        self.assertLess(z,p.A*L(mid)+p.j-(1-p.A)*p.cutoff(0,p.b))
        self.assertGreaterEqual(z,p.A*L(mid)+p.j-(1-p.A)*p.cutoff(0,mid))
        self.assertGreater(p.cutoff(0,mid),p.cutoff(0,p.b))
        delayed=p.Packet(F(999),F(999),F(1000))
        prior=(p.a,p.b)
        # A pending report cannot be consulted.
        after,_=p.update(0,prior,(x,z),(delayed,delayed))
        self.assertEqual(after[1],p.b)
        self.assertGreaterEqual(after[0],L(p.b))

    def test_replay(self):
        replay.replay()


if __name__=="__main__":
    unittest.main()
