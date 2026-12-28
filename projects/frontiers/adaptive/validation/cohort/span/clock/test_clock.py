"""Independent checks of (left, right] cells and the timing of feedback."""
import csv
from fractions import Fraction as F
from math import ceil, floor
import unittest
import continuous as cc
import observe as obs
import steps as st
import tables
from steps import a,b,d,D,j,rho,A,B,K,GAPS,u,eta


def bounds(child,gap):
    for l,h,m,p in child:
        if m==a:
            continue
        # Recompute directly at the two limits, not via the production stack.
        s=gap-p-j-rho
        lo=max(m+j-(1-A)*(l-D),A*(m+max(s,0))+j-s)
        hi=l-j-(1-B)*(m+D)
        yield m,ceil(lo),floor(hi)


class Clock(unittest.TestCase):

    def test_all_compositions(self):
        groups=list(cc.partitions())
        self.assertEqual(len(set(groups)),16)
        self.assertTrue(all(sum(v)==5 and min(v)>0 for v in groups))
        for v in groups:
            t=cc.restriction(v)
            if len(v)<=3:
                self.assertIsNone(t)
            elif v==cc.PATTERN:
                self.assertLess(15823,t)
                self.assertLess(t,15824)
            else:
                self.assertGreater(t,15907)
        l,q,g=cc.optimum()
        self.assertEqual(cc.restriction(cc.PATTERN),sum(g))
        self.assertEqual([round(float(K-x),4) for x in q],[15186.6467,16174.8357])
        self.assertGreater(l[1](b),a)

    def test_endpoints_and_lookup(self):
        _,*stages=st.program()
        for stage in stages:
            self.assertEqual(len(stage),2592)
            for t in stage:
                self.assertEqual(st.query(stage,t.right),t)
                self.assertEqual(st.query(stage,t.left+(t.right-t.left)/10**6),t)
            for z in [a+d,b+1]:
                with self.assertRaises(ValueError):
                    st.query(stage,z)

    def test_final_interval(self):
        for l,h,m,p in st.program()[-1]:
            # Outgoing y above m+d must have p <= X(y-d,y).
            low=max(l,m+d)
            self.assertLessEqual(p,low-j-(1-B)*(low-d+D))
            self.assertGreaterEqual(p,h-d+j-(1-A)*(h-D))
            self.assertGreaterEqual(p,A*(h-D)+j-(d-D))
            self.assertLess(p-1,h-d+j-(1-A)*(h-D))

    def test_every_prefix(self):
        first,*ts=st.program()
        # At each U check all previous child bands, including the left limit
        # of the current step. No monotonicity of either bound is assumed.
        for i in (1,2):
            edges=list(bounds(ts[i],GAPS[i]))
            offset=len(ts[i])-len(edges)
            distinct=sorted(set([a]+[v[0] for v in edges]))
            idx={z:i for i,z in enumerate(distinct)}
            compact=[(idx[m],low,high) for m,low,high in edges]
            for k,(l,h,m,p) in enumerate(ts[i-1]):
                if k<offset:
                    self.assertEqual(m,a)
                    continue
                upto=k-offset+1
                self.assertTrue(compact[upto-1][1]<=p<=compact[upto-1][2])
                level=idx[m]
                # Scan in reverse until the inherited lower bound is enough.
                for r in range(upto-1,-1,-1):
                    child,lo,hi=compact[r]
                    if child<=level:
                        break
                    if not lo<=p<=hi:
                        self.fail((i,k,r,p,lo,hi))
        self.assertEqual(first,(4599,3618))
        for _,lo,hi in bounds(ts[0],GAPS[0]):
            self.assertTrue(any(lo<=v<=hi for v in first))

    def test_lower_arithmetic(self):
        self.assertEqual(st.program(None),st.program())
        (x,_),t1,t2,t3=st.program()
        cases=list(st.lower_prices())
        self.assertEqual(len(cases),19656)
        self.assertEqual(min(cases),(15907,*GAPS,4859,4977,5019))
        self.assertEqual(sum(row[0]==15907 for row in cases),1)
        # One second less in any gap fails at the top with these same leads.
        for t,g in zip((t1,t2,t3),GAPS):
            _,_,m,p=t[-1]
            s=g-p-j-rho
            self.assertGreaterEqual(x,st.S(m,s))
            self.assertLess(x,st.S(m,s-1))
            x=p

    def test_packet_and_clock(self):
        q=F(5000)
        x=F(3600)
        for alpha in (A,B):
            for start in (-j,j):
                end=-x+start+alpha*q
                for e in (eta,-eta):
                    for err in (-D/2,D/2):
                        pkt=obs.Packet(q+err,end+e,end+rho)
                        lo,hi=obs.extend(x,pkt)
                        self.assertLessEqual(lo,q-max(0,end))
                        self.assertGreaterEqual(hi,q+max(0,-end))
        with self.assertRaises(ValueError):
            obs.extend(x,obs.Packet(q,0,10000))
        with self.assertRaises(ValueError):
            obs.extend(x,obs.Packet(-10000,0,0))
        with self.assertRaises(ValueError):
            obs.update(1,(a,b),[1000,2000],[None,None])
        def impossible(*_):
            self.fail('invalid timing should be rejected before requesting tests')
        for i in range(3):
            gaps=[g+10 for g in GAPS]
            gaps[i]-=1
            with self.assertRaises(ValueError):
                obs.replay(impossible,tables.starts(gaps),processing=10)

    def test_late_report_invariance(self):
        # Make the two records agree through group closure. The API must not
        # infer an earlier ending or a charge from an unread late packet.
        first=st.program()[0]
        res=obs.update(0,(a,b),first,(None,None))
        for z in (F(0),F(7000)):
            late=obs.Packet(z,F(10000),F(10000))
            self.assertEqual(obs.update(0,(a,b),first,(late,late)),res)

    def test_replay_and_delays(self):
        tables.verify()
        with (st.HERE/'observed.csv').open() as f:
            r=list(csv.DictReader(f))
        for forecast,expected in [('equal',[6,11,8]),('previous',[10,10,10])]:
            self.assertEqual([sum(int(x['fits']) for x in r
                                  if x['planning']==forecast and x['plan']==plan)
                              for plan in ['original','retest','whole_minute']],expected)


if __name__=='__main__':
    unittest.main()
