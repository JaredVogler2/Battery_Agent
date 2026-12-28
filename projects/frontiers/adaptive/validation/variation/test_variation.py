"""Run python3 -B test_variation.py. Standard library, no network."""
from fractions import Fraction as R
from random import Random
import unittest

import planner as p
from planner import Game, Band, Meter, Trial, Incompatible, observe
from inverse import Family, Reading
from crossings import Population
from sequence import Sequence
from solve import readings, TARGET
from crosscheck import all_blocked, bad_starts, excluded, can_share
import tables
import lithium


class Tests(unittest.TestCase):
    def test_report_error_counterexample(self):
        prior=Band(5,10)
        report=1
        h=R(1,2)
        tr=Trial(h,Meter.fixed(10))
        z=observe(prior,tr,report,1).limits(1)
        self.assertEqual((z.low,z.high),(0,4))
        naive=prior.observe(Trial(h,Meter.fixed(10,error=1)),report).limits(1)
        self.assertEqual(naive.high,R("3.5"))
        self.assertEqual(observe(prior,tr,report,1,R(".6"),0).limits(1),z)
        with self.assertRaises(Incompatible):
            observe(prior,tr,report,1,R(".61"),0)
        self.assertEqual(Game(5,10,1,tr.meter,0,1).decide(0,10,1,4).start,h)

    def test_observe_prior_and_inconsistent(self):
        b=Band(5,10).exact(1,4)
        tr=Trial(R(1,2),Meter(10,12,R(".1"),R(".1")))
        post=observe(b,tr,1,1,R(".6"),R(".01"))
        self.assertEqual(post.limits(1).low,4)
        with self.assertRaises(Incompatible):
            observe(post,tr,8,1)
        with self.assertRaises(Incompatible):
            observe(b,tr,100,100)
        with self.assertRaises(ValueError):
            observe(b,tr,1,-1)

    def test_arbitrary_rate_strict_endpoint(self):
        r=Reading(0,1,1,1)
        zero=Population([r],[0],1,1)
        self.assertFalse(zero.limits(0).closed_low)
        with self.assertRaises(Incompatible):
            zero.replay(0,0)
        pop=Population([r],[R(".1")],1,1)
        self.assertTrue(pop.limits(0).closed_low)
        self.assertEqual(pop.replay(0,0)[1][0][1],1)
        # An exact zero stop and full stop at the same start can coexist
        # with arbitrarily small positive mismatch when the slopes tie.
        rows=[Reading(0,1,0,0),r]
        with self.assertRaises(Incompatible):
            Population(rows,[0,0],1,1)
        tiny=R(1,100000)
        dual=Population(rows,[0,tiny],1,1)
        _,samples=dual.replay(0,0)
        self.assertEqual([s[1] for s in samples],[0,1])
        with self.assertRaises(Incompatible):
            Population([Reading(1,1,11,None)],[3],1,10)

    def test_arbitrary_rate_replay(self):
        rng=Random(20261228)
        count=0
        for n in range(180):
            L=rng.randint(1,6)
            rows=[]
            for _ in range(4):
                l=rng.randint(0,8)
                rows.append(Reading(rng.randint(0,5),rng.randint(1,7),l,
                                    rng.randint(l,11) if rng.randrange(4) else None))
            errors=[R(rng.randint(0,4),2) for _ in rows]
            try:
                pop=Population(rows,errors,L,10)
            except Incompatible:
                continue
            t=R(7,4)
            z=pop.limits(t)
            for y in [(z.low+z.high)/2]+([z.low] if z.closed_low else [])+([z.high] if z.closed_high else []):
                parent,traces=pop.replay(t,y)
                self.assertEqual(pop.value(parent,t),y)
                for row,u,(sample,q) in zip(rows,errors,traces):
                    self.assertEqual(pop.value(sample,row.h+q/row.rate),q)
                    for s in (0,t,row.end(),row.h+q/row.rate,12):
                        self.assertLessEqual(abs(pop.value(parent,s)-pop.value(sample,s)),u)
            count+=1
        self.assertGreater(count,50)

    def test_lan_zero_and_fast(self):
        for rate in (50,100):
            for speed in (25,50,65,100):
                raw=list(readings(rate,1))
                self.assertEqual(Population(raw,[0]*6,speed).limits(TARGET),
                                 Family(raw,speed).limits(TARGET))
                if rate>speed:
                    b=Band(speed)
                    for r in raw:
                        b=observe(b,Trial(r.h,Meter.fixed(rate,error=1)),r.low+1,2)
                    self.assertEqual(b.limits(TARGET),Population(raw,[2]*6,speed).limits(TARGET))

    def test_reach_endpoints(self):
        rng=Random(10119)
        for _ in range(65):
            slow, fast=rng.randint(8,16), rng.randint(16,24)
            m=Meter(slow,fast,R(1,6),R(rng.randrange(5),4))
            L,u=rng.randint(1,7),R(rng.randrange(8),2)
            a,b=rng.randrange(40),rng.randrange(60,100)
            n=rng.randint(1,5)
            for end in (False,True):
                seq=Sequence(L,100,m,stamped=end)
                game=Game(L,100,20,m,0 if end else None,u)
                width=2*u+seq.value(a+u,b-u,n)
                self.assertTrue(game.decide(a,b,n,width).passes)
                self.assertFalse(game.decide(a,b,n,width-R(1,10000000)).passes)

    def test_same_rate_and_boundaries(self):
        m=Meter.fixed(10,R(1,2),1)
        for eta in (None,0,R(1,5),R(1,3),R(4,5)):
            g=Game(5,20,4,m,eta,2)
            self.assertTrue(g.decide(1,4,3,3).passes)
            self.assertFalse(g.decide(1,4,99,R(299,100)).passes)
            for d in (R(8),R(10),R(12)):
                answer=g.decide(1,19,1,d)
                pieces=bad_starts(g,1,19,d)
                self.assertNotEqual(answer.passes,all_blocked(g,pieces))
                if answer.passes:
                    self.assertFalse(excluded(answer.start,pieces))
        with self.assertRaises(ValueError):
            Game(5,100,1,m)
        with self.assertRaises(ValueError):
            Game(5,10,2,Meter.fixed(10,0,1),0)

    def test_improved_two_stage_certificate(self):
        g,d=tables.DEMO,tables.DSTAR
        answer=g.decide(0,100,2,d)
        self.assertEqual(answer.start,R(108893,263270))
        self.assertFalse(g.decide(0,100,2,d-R(1,10**10)).passes)
        k,_=g.step(((R(0),d-4),(102-d,R(98))))
        self.assertEqual(p.ev(k,R(2)),R(5827067,94025))
        self.assertEqual(k[-1][0],R(4116757,63937))
        A,B,H,_,j=g.scales
        x=(g.target-answer.start)*g.L
        self.assertEqual(x,p.ev(k,R(2))-(1-B)*2-j)
        self.assertEqual(x,k[-1][0]-(1-A)*98+j)
        # Independent raw projection. The only allowable first start is a singleton.
        bad=bad_starts(g,0,100,d,k)
        self.assertFalse(excluded(answer.start,bad))
        self.assertTrue(all_blocked(g,bad+[(answer.start,True,answer.start,True)]))
        for a,b in [(R(0),p.ev(k,R(2))+2),(k[-1][0]-2,R(100))]:
            self.assertTrue(can_share(g,answer.start,a,b))
            self.assertTrue(all_blocked(g,bad_starts(g,a,b,d-R(1,10**10))))
            decision=g.decide(a,b,1,d)
            self.assertFalse(excluded(decision.start,bad_starts(g,a,b,d)))
            lo,hi=a+2,b-2
            self.assertEqual(B*lo+d-4-j,max(A*hi-(d-4)+j,
                             hi-(1-B)*(d-4)/H+(2-A-B)*j/H))

    def test_clock_projection(self):
        # Compare individual Bellman transitions against direct raw-time projection.
        for m in (Meter(8,13,R(1,4),R(1,4)),Meter(11,13,R(1,5),1),Meter(9,21,0,0)):
            for eta in (R(1,10),R(1,2),R(2,3)):
                g=Game(7,50,8,m,eta,1)
                for a,b in [(R(0),R(50)),(R(9),R(42))]:
                    d=g.limit(a,b)+R(1,2)
                    if d>=b-a:
                        continue
                    k=((R(0),d-2),(b+1-d,b-1))
                    for n in range(1,5):
                        bad=bad_starts(g,a,b,d,k)
                        ans=g.decide(a,b,n,d)
                        self.assertNotEqual(ans.passes,all_blocked(g,bad))
                        if ans.start is not None:
                            self.assertFalse(excluded(ans.start,bad))
                        k,_=g.step(k)

    def test_parent_and_specimen_witnesses(self):
        for x,y in [(0,0),(5,110),(20,20),(50,50),(51,51)]:
            readings0=lithium.data(R(x,1000),R(y,1000))
            u,key=lithium.needed(readings0)
            lines,specimens=lithium.witness(readings0,u)
            self.assertTrue(all(c>=0 and 0<=m<=lithium.L for c,m in lines))
            for record,(q,shift) in zip(readings0,specimens):
                self.assertLessEqual(abs(shift),u)
                self.assertTrue(record.low<=q<=record.high)
                self.assertEqual(q,min(c+m*record.age(q) for c,m in lines)+shift)
            if u:
                with self.assertRaises(ValueError):
                    lithium.witness(readings0,u-R(1,10**9))
                # Direct necessary chord condition at the binding triple.
                i,j,k=map(int,key.split("-"))
                left,mid,right=[readings0[t] for t in (i,j,k)]
                t1,t2,t3=left.age(left.low),mid.age(mid.high),right.age(right.low)
                chord=(left.low*(t3-t2)+right.low*(t2-t1))/(t3-t1)
                self.assertEqual(2*u,chord-mid.high)

    def test_tables(self):
        for name,data in tables.tables().items():
            self.assertEqual((p.HERE/name).read_text(),data,name)


if __name__=="__main__":
    unittest.main()
