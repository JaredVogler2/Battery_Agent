"""Offline tests of the F20 batch review. Run python3 -B test_review.py."""
from fractions import Fraction as R
from random import Random
import csv
import unittest

from batches import Game, Meter, HERE, fixed_width, plan, bracket
import evaluate
import certificate
import replay


class BatchTest(unittest.TestCase):
    def test_classical(self):
        for speed,rate in [(1,10),(9,10),(3,7)]:
            for u in (0,2):
                g=Game(speed,30,10,Meter.fixed(rate),0,u)
                for allocation in [(1,), (1,1,1), (4,), (2,2), (2,3,4)]:
                    core=R(29-2*u)
                    for k in allocation:
                        core/=1+k*R(2*rate-speed,speed)
                    expected=2*u+core
                    self.assertTrue(plan(g,1,30,allocation,expected).passes)
                    self.assertFalse(plan(g,1,30,allocation,expected-R(1,10**20)).passes)
                    if len(allocation)==1:
                        self.assertEqual(expected,fixed_width(g,1,30,allocation[0]))
                    if set(allocation)=={1}:
                        self.assertEqual((29-2*u)*R(speed,2*rate)**len(allocation),core)

    def test_exact_gates(self):
        g=Game(140,100,R(4,5),Meter(170,250,R(1,20)),R(3,25),2)
        d=R(57477026,1598425)
        self.assertEqual(fixed_width(g,0,100,2),R(87022,2125))
        self.assertEqual(plan(g,0,100,(1,1),d).starts,(R(108893,263270),))
        self.assertFalse(plan(g,0,100,(1,1),d-R(1,10**20)).passes)
        # The clock gate itself can be active in the parallel minimum.
        g,a,b=next((g,a,b) for c,s,g,a,b,_,_ in evaluate.scenarios() if c=="lan" and s==60)
        self.assertEqual(fixed_width(g,a,b,6),g.gate+2*g.mismatch)
        self.assertTrue(plan(g,a,b,(6,),g.gate+2*g.mismatch).passes)

    def test_random_closed_and_composed(self):
        rng=Random(526405)
        for _ in range(400):
            slow=rng.randint(12,30)
            fast=slow+rng.randrange(8)
            eta=rng.choice((None,R(0),R(1,8),R(1,2)))
            drift=R(rng.randrange(6),24)
            error=R(rng.randrange(10),3)
            if eta is not None:
                error=min(error,fast*drift)
            g=Game(rng.randrange(1,slow),30,4,Meter(slow,fast,drift,error),eta,rng.randrange(4))
            a,b=rng.randrange(15),rng.randrange(15,31)
            n=rng.randint(1,6)
            d=fixed_width(g,a,b,n)
            p=plan(g,a,b,(n,),d)
            self.assertTrue(p.passes)
            self.assertTrue(all(t>=drift for t in p.starts))
            if d:
                self.assertFalse(plan(g,a,b,(n,),d-R(1,10**20)).passes)
            m=(d+g.limit(a,b))/2
            self.assertEqual(plan(g,a,b,(1,)*n,m).passes,g.decide(a,b,n,m).passes)

    def test_edge_conditions(self):
        with self.assertRaises(ValueError):
            Game(1,10,5,Meter.fixed(5,error=1),0)
        g=Game(2,10,5,Meter.fixed(5),0,2)
        for a,b in [(0,3),(2,6),(8,10)]:
            self.assertEqual(fixed_width(g,a,b,9),b-a)
        self.assertEqual(fixed_width(g,0,10,0),10)
        with self.assertRaises(ValueError):
            plan(g,0,10,(1,0),6)

    def test_physical_certificates(self):
        rows=certificate.load()
        self.assertEqual(len(rows),90)
        certificate.verify_lower(rows)
        self.assertEqual(certificate.dump(),(HERE/"conflicts.csv").read_text())
        self.assertGreater(len(certificate.verify_upper()),0)
        # Direct projection on the actual starts, no cover equations.
        g,a,b,w,*_=replay.setup()
        starts=plan(g,a,b,(6,),w).starts
        self.assertEqual(w,max(y-x for x,y in certificate.vertices(g,a,b,starts)))

    def test_separation(self):
        g,a,b,w,data,band,v,y=replay.setup()
        records,posts=replay.series()
        for row in records:
            stage,i,j,h,t,r,c,z,end,value,target=row
            if stage=="old":
                self.assertLessEqual(abs(z-c),data[j-1].error)
            self.assertEqual(end,t+c/r)
            self.assertLessEqual(abs(c-value),g.mismatch)
        h=records[-1][3]
        top=replay.sample(band,g,v,y,0,h+g.meter.drift,g.meter.slow)
        bottom=replay.sample(band,g,v,y,1,h-g.meter.drift,g.meter.fast)
        self.assertGreater(bottom-top-2*g.meter.error,R(".05319"))
        self.assertEqual(replay.outputs()[0],(HERE/"replay.csv").read_text())
        self.assertTrue(all(p.high-p.low<=R(".107") for p in posts[1:]))

    def test_first_clock_gain(self):
        g,a,b,*_=replay.setup()
        exact=Game(g.L,g.cap,g.target,g.meter,0,g.mismatch)
        blind=Game(g.L,g.cap,g.target,g.meter,None,g.mismatch)
        for n in range(1,49):
            self.assertEqual(fixed_width(exact,a,b,n),fixed_width(blind,a,b,n))
        self.assertLess(fixed_width(exact,a,b,49),R(".100"))
        self.assertGreater(fixed_width(blind,a,b,49),R(".100"))

    def test_age_order(self):
        # In Table 2 totals, 1 h to 2 h labels would reverse capacity.
        charges=[R(x) for x in ("17.607","17.727","17.553")]
        ages=[h+q/R(".96") for h,q in zip((R(".5"),1,2),charges)]
        self.assertEqual(sorted(ages),ages)
        self.assertEqual((max(charges)-min(charges))/2,R(".087"))

    def test_claim_index(self):
        with (HERE/"screen.csv").open() as f:
            rows=list(csv.DictReader(f))
        self.assertEqual(len(rows),37)
        self.assertEqual([sum(k in r["screen"] for r in rows) for k in ("plan","trial","bound")],
                         [29,6,2])
        self.assertIn("US-10992156-B2",{r["identifier"] for r in rows})

    def test_tables(self):
        evaluate.verify()


if __name__=="__main__":
    unittest.main()
