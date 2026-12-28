"""Exact unit, metamorphic, adversarial and replay tests."""
from fractions import Fraction as R
from itertools import product
from random import Random
from dataclasses import replace
import os
import unittest
from elapsed import Game, Pair, Report, plan, prices
from general import simultaneous,probes,reserve,probe_bound,limited,short_edge
from campaign import Campaign,campaigns,simulate,zhang
from stagger import choose
from batches import fixed_width,plan as plan_batch
import results


class PairTests(unittest.TestCase):
    def test_prices(self):
        # Published scale and seeded synthetic bands, including extreme ratios.
        rng=Random(62200)
        cases=[g for _,g,_,_ in results.cases()]
        for _ in range(250 if os.getenv("F20_EXTENSIVE") else 64):
            A=R(rng.randint(1,99),100)
            B=R(rng.randint(1,int(A*100)),100)
            a,b=sorted((rng.randint(0,100),rng.randint(0,100)))
            cases.append(Pair(1,100,100,a,b,1/A,1/B,rng.randint(0,6),rng.randint(0,70)))
        for g in cases:
            game=Game(g.L,g.cap,g.T,g.meter,0,g.mismatch)
            p=prices(g)
            self.assertTrue(p.serial<=p.ordered<=p.optimum<=p.fixed<=p.one<=p.prior)
            self.assertEqual(p.fixed,fixed_width(game,g.low,g.high,2))
            self.assertEqual(p.one,fixed_width(game,g.low,g.high,1))
            self.assertTrue(game.decide(g.low,g.high,2,p.serial).passes)
            if p.serial:
                self.assertFalse(game.decide(g.low,g.high,2,p.serial*(1-R(1,10**15))).passes)
            self.assertEqual(plan(g).width,p.optimum)
            self.assertLessEqual(simultaneous(g,2).lower,p.optimum)

    def test_time_reversal(self):
        w=Pair(1,".20",1,0,1,10,10)
        z=prices(w)
        self.assertEqual((z.serial,z.ordered,z.optimum,z.fixed),
                         (R(1,400),R(1,210),R(1,115),R(1,39)))
        self.assertEqual(plan(w).mode,"pilot")
        short=replace(w,T=".1")
        self.assertEqual(plan(short).mode,"ordinary")
        late=replace(w,delay=1)
        self.assertEqual(plan(late).mode,"fixed")
        self.assertEqual(prices(late).serial,z.serial)

    def test_invalid(self):
        g=Pair(1,2,1,0,1,10,10)
        run=plan(g)
        with self.assertRaises(ValueError):
            replace(g,slow=1)
        with self.assertRaises(ValueError):
            replace(g,T=0)
        with self.assertRaises(ValueError):
            Report(g.trial(run.x),1,g.T)
        with self.assertRaises(ValueError):
            run.second(Report(g.trial(0),0,g.T))
        with self.assertRaises(ValueError):
            simultaneous(g,1,0,".1")
        self.assertEqual(run.second(None),run.fallback_age)

    def test_short_horizon(self):
        # Every possible percentage of available lead, with different priors.
        for i in range(1,12):
            for j in range(15):
                A=R(i,12)
                for a in (0,R(2,9),R(2,3)):
                    g=Pair(1,A+R(j,30),1,a,1,1/A,1/A,0,R(j%3,30))
                    p=prices(g)
                    self.assertEqual(p.serial,A*A*(1-a)/4)
                    self.assertLessEqual(simultaneous(g,2).lower,p.optimum)
                    self.assertLessEqual(p.optimum,simultaneous(g,2).fixed)


class BudgetTests(unittest.TestCase):
    def test_any_flags(self):
        for fast in (10,11,15):
            g=Pair(1,1,1,0,1,10,fast,".01",".02")
            n=12
            for m in range(1,8):
                xs=probes(g,n,m)
                for flags in product((True,False),repeat=len(xs)):
                    low,high,starts=reserve(g,n,m,flags)
                    if high<=low:
                        continue
                    v=low
                    d=probe_bound(g,n,m)-g.pad
                    for x in reversed(starts):
                        self.assertTrue(0<=x<=g.A*g.b and x<=g.B*v+d)
                        v=(x+(1-g.A)*d)/g.A
                    self.assertGreaterEqual(v+d,high)
                    self.assertLessEqual(len(starts)+len(xs),n)

    def test_short_campaign(self):
        g=Pair(1,".12",1,0,1,10,10)
        self.assertEqual(short_edge(g),R(12,19))
        with self.assertRaises(ValueError):
            probes(g,128,16)
        d,high,low=limited(g,128,100,12)
        self.assertLess(d,simultaneous(g,128).fixed)
        self.assertGreaterEqual(d,simultaneous(g,128).lower)
        self.assertLess(max(probes(low,28,12)),g.L*g.T)
        v=low.b-d
        for x in reversed(high):
            self.assertLessEqual(x,g.A*v+d)
            v=(x+(1-g.A)*d)/g.A
        self.assertGreaterEqual(v+d,g.b)

    def test_long_run(self):
        for T in (".2",".12"):
            g=Pair(1,T,1,0,1,10,10)
            cut=short_edge(g)
            edge=(1-g.A)*cut
            limit=g.A*(1-edge)/(2-g.A)
            n=10000
            p=simultaneous(g,n)
            if T==".2":
                upper=probe_bound(g,n,256)
            else:
                upper=limited(g,n,8343,113)[0]
            self.assertLess(n*p.lower,limit)
            self.assertLess(limit,n*upper)
            self.assertLess(n*upper,limit*R(115,100))

    def test_meter(self):
        rng=Random(618)
        for _ in range(80):
            fast=rng.randint(16,100)
            b=rng.randint(80,100)
            g=Pair(4,20,100,rng.randint(0,b),b,16,fast,rng.randint(0,3),2)
            delta,error=R(1,10),R(1,3)
            from elapsed import Meter
            game=Game(4,100,20,Meter(16,fast,delta,error),0,g.mismatch)
            for n in (1,2,6):
                v=simultaneous(g,n,delta,error)
                self.assertEqual(v.fixed,fixed_width(game,g.low,g.high,n))
                self.assertTrue(v.floor<=v.lower<=v.fixed)
                locked=replace(g,delay=v.lock_lag)
                self.assertEqual(simultaneous(locked,n,delta,error).lower,v.fixed)


class TimingTests(unittest.TestCase):
    def test_diameter(self):
        c,prior=zhang(0,60)
        g=c.pair
        v=prior.limits(g.T)
        self.assertAlmostEqual(float(v.low),.416208588,8)
        self.assertAlmostEqual(float(v.high),1.000788,8)
        for n in (1,2,5,6,10,20,48,49):
            p=simultaneous(g,n,c.drift,c.error)
            self.assertEqual(p.lower,p.fixed)
            self.assertEqual(p.lower<=c.goal,n==49)
            self.assertEqual(bool(c.necessary_span(n)),n<49)
        game=Game(g.L,g.cap,g.T,c.meter,c.stamp,g.mismatch)
        self.assertFalse(game.decide(v.low,v.high,4,c.goal).passes)
        self.assertTrue(game.decide(v.low,v.high,5,c.goal).passes)
        for order in ((2,3),(1,2,1,1),(2,1,1,1),(5,5),(10,)):
            late=(g.b-g.a-c.D,)*(len(order)-1)
            self.assertEqual(choose(c,order,late) is not None,
                             plan_batch(game,g.low,g.high,order,c.goal).passes)

    def test_reporting(self):
        c=Campaign((2,1,1,1),5700)
        start=c.next_starts(0,c.prior)
        self.assertEqual([s for _,s in start],[15265,16189])
        post=c.advance(0,c.prior,start,[None,None])
        self.assertEqual(c.next_starts(1,post)[0][1],14932)
        with self.assertRaises(ValueError):
            c.advance(0,c.prior,start,[None,(1,8)])
        with self.assertRaises(ValueError):
            c.model.update(c.prior,[start[0][0]],[None])
        with self.assertRaises(ValueError):
            zhang(0,60,60)
        for trial in campaigns():
            for row in simulate(trial,31):
                self.assertEqual(row[10]%trial.tick_s,0)

    @unittest.skipUnless(os.getenv("F20_COHORT_DOCS"),"Optional agency image files")
    def test_claim_scans(self):
        from pathlib import Path
        from check_docs import verify
        keystore=os.getenv("F20_COHORT_HITS")
        verify(Path(os.environ["F20_COHORT_DOCS"]),Path(keystore) if keystore else None)

    def test_timeline(self):
        import timeline
        self.assertEqual((results.HERE/"timing.svg").read_text(),timeline.render())

    def test_all_tables(self):
        results.verify()


if __name__=="__main__":
    unittest.main()
