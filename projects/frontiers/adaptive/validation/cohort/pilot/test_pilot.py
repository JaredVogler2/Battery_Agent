"""Independent grid cover, scheduling and measured-record checks."""
from fractions import Fraction as F
from itertools import combinations, product
from math import floor,ceil
import os
from pathlib import Path
import unittest

import records
import gate
import threshold
import timing
import deadline as d
import reserve
import decision
import witness


def reverse(tick,shift,exclusive=False):
    """Cover downwards, opposite to deadline.frontier. Direct rational constraints."""
    v=d.GOAL
    n=0
    while v>d.W.a:
        t=d.W.age(d.W.Y(v)+shift)*3600/tick
        h=(ceil(t)-1 if exclusive else floor(t))*F(tick,3600)
        x=d.W.lead(h)
        earlier=(x-d.W.X(0))/d.W.B
        if earlier>=v or h<d.W.g.meter.drift:
            return None
        v=earlier
        n+=1
    return n


class Pilot(unittest.TestCase):
    def test_measurements(self):
        rows=timing.read('times')
        self.assertEqual(len(rows),20)
        for i,r in enumerate(rows,1):
            self.assertEqual(r['cycle'],str(i))
            self.assertEqual(F(r['end_s'])-F(r['start_s']),F(r['duration_s']))
            self.assertLess(F(r['gap_max_s']),31)
            self.assertLessEqual(F(r['end_v']),F('1.50'))
            self.assertGreater(F(r['prior_v']),F('1.50'))
            self.assertEqual(int(r['n_2V']),2 if i==1 else 1)
        plateaus=[r for r in timing.read('plateaus') if r['omitted_repeat']=='0']
        self.assertEqual(len(plateaus),9)
        for r in plateaus:
            self.assertEqual(F(r['fresh_total_mean']),1)
            self.assertLess(F(r['max_share_sum_error']),F('1e-12'))
            self.assertLess(F(r['max_error_sum']),F('1e-12'))
        timing.run()
        reserve.run()
        self.assertEqual(tuple(map(int,timing.PLAN)),(5460,5520,5460))
        self.assertEqual(timing.VIRTUAL,d.rule.GAPS)

    def test_gate(self):
        raw=list(gate.observed())
        self.assertEqual(len(raw),6)
        need,l,r,band=gate.limits(raw)
        self.assertEqual(need,0)
        self.assertEqual(band,((d.W.a-d.rule.u)*1000,(d.W.b+d.rule.u)*1000))
        model=gate.load(records.HERE/'example.csv')
        best,first,last,band=gate.limits(model)
        self.assertIsNone(band)
        self.assertEqual(best,F(215,6))
        self.assertEqual(first,'synthetic_B')
        self.assertEqual(last,'synthetic_A')
        for rset in [raw,model]:
            best=gate.limits(rset)[0]
            for row in rset:
                for t in (row.t_lo,row.t_hi):
                    z=gate.limits(rset,best,t)[-1]
                    self.assertLessEqual(*z)
        with self.assertRaises(ValueError):
            gate.limits(model*2)
        with self.assertRaises(ValueError):
            gate.box(dict(zip(gate.FIELDS,['a',1,0,680,680,3,0,900,1])))

    def test_stream(self):
        # Every assignment on an uneven clock, extra specimens and ties.
        for offsets in product((0,1,2),repeat=6):
            t=sorted(i+j for i,j in zip((0,0,5322,10702,10703,16009),offsets))
            feasible=[idx for idx in combinations(range(6),5)
                      if all(t[v]-t[u]>=g+10 for u,v,g in
                             zip(idx[1:],idx[2:],timing.VIRTUAL))]
            chosen=timing.stream(t)
            self.assertEqual(len(chosen)==5,bool(feasible))
            if feasible:
                self.assertEqual(tuple(i for i,v in chosen),min(feasible))
        with self.assertRaises(ValueError):
            timing.stream([0,4,2])
        with self.assertRaises(ValueError):
            timing.stream([0],-1)

    def test_deadline(self):
        d.run()
        for row in timing.read('horizons'):
            tick=int(row['tick_s'])
            n=row['budget']
            if row['used']=='impossible':
                count=reverse(tick,0)
                self.assertTrue(count is None or (n!='any' and count>int(n)))
                continue
            seconds=F(int(row['seconds_num']),int(row['seconds_den']))
            s=(seconds-d.LAG)/7200
            shift=d.W.A*max(0,s)-s+d.TURN
            self.assertEqual(reverse(tick,shift),int(row['used']))
            nxt=reverse(tick,shift,True)
            self.assertTrue(nxt is None or (n!='any' and nxt>int(n)))
        self.assertEqual(d.seconds(d.optimum(1,50)[0]),F(375173,2165))
        self.assertEqual(d.seconds(d.optimum(1)[0]),F(167551,2805))
        self.assertEqual(d.check_last(),F('19975.2'))

    def test_matching(self):
        records.save('witnesses',witness.rows(),False)
        packs=list(witness.pack(50))
        self.assertEqual(len(packs),51)
        for i,p,lo,hi in packs:
            self.assertGreaterEqual(hi,lo)
            self.assertGreater(p.reference(2,F('5.5'))-p.reference(1,F('5.5')),F('0.100'))
        _,p,lo,hi=next(witness.pack(None))
        self.assertGreater(lo,hi)
        self.assertGreater(witness.check_pair(p,lo,hi),0)

    def test_five_finish(self):
        # No last message is needed if that test demonstrably remains pending.
        rule=d.rule
        s=rule.d-rule.D
        for i in range(21):
            y=rule.a+rule.d+F(i,20)*(rule.b-rule.a-rule.d)
            x=rule.lead(3,y)
            l,h=decision.decide((rule.a,y),[x],rule.j,s,[None])
            self.assertEqual(h-l,F(1,10))
            with self.assertRaises(ValueError):
                decision.decide((rule.a,y),[x],rule.j,s,[rule.Packet(0,0,0)])

    def test_snapshot(self):
        interval=decision.snapshot(records.HERE/'synthetic_snapshot.csv')
        self.assertLess(interval[0],708.50)
        self.assertGreater(interval[1],708.51)
        self.assertTrue(0<=interval[1]-interval[0]<=100.000001)
        with self.assertRaises(ValueError):
            decision.message(F('.6'),d.W.j,0,d.rule.Packet(0,0,10))
        with self.assertRaises(ValueError):
            decision.message(F('.6'),d.W.j,0,d.rule.Packet(0,-1,0))
        with self.assertRaises(ValueError):
            decision.message(F('.6'),d.W.j,0,d.rule.Packet(0,0,0))

    @unittest.skipUnless(os.getenv('F20_PILOT_DATA'),'optional Capkova Zenodo data')
    def test_sources(self):
        directory=Path(os.environ['F20_PILOT_DATA'])
        records.run(directory)
        threshold.run(directory)

    @unittest.skipUnless(os.getenv('F20_EXTENSIVE'),'optional physical history solver')
    def test_censored(self):
        decision.run()


if __name__=='__main__':
    unittest.main()
