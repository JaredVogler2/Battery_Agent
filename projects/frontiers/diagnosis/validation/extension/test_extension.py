"""Offline mathematical checks and optional source replays for F16 extension."""
import csv
from fractions import Fraction
from itertools import product
from math import inf
import os
from random import Random
import unittest

import claims
import compare
import cui_source
import events
import extract
import figure
from intervals import Step,solve,update,combine,minimum_capacity,first_exclusion
import schedule
import source
import study
import thresholds


def enumerate_reach(steps,gs,capacity,constant=False,limited=True):
    """Independent exhaustive integer occupancy graph for small lattice data.

    At fixed integer g, the continuous bounds are integers. Nonempty intervals
    therefore contain integer states and exact integer propagation is possible.
    """
    states=set(range(capacity+1))
    for r,g in zip(steps,gs):
        delta_min=r.low-g*r.vmax-r.sink if limited else -inf
        delta_max=r.high-(g*r.vmin if constant else 0.)
        states={t for j in states for t in range(capacity+1)
                if delta_min<=t-j<=delta_max}
    return states


class Bounds(unittest.TestCase):
    def setUp(self):
        self.rng=Random(123)

    def random_step(self):
        a=self.rng.randint(-4,5)
        v=self.rng.randrange(3)
        return Step(a,a+self.rng.randrange(3),v,v+self.rng.randrange(3),
                    self.rng.randrange(3),1)

    def test_integer_graph(self):
        for _ in range(100):
            steps=[self.random_step() for j in range(5)]
            for cap in (3,7):
                answer=solve(steps,cap)
                for g in range(4):
                    for limited in [False,True]:
                        states=enumerate_reach(steps,[g]*len(steps),cap,True,limited)
                        self.assertEqual(bool(states),
                              answer.contains(g) if limited else g<=answer.high)
                        self.assertEqual(bool(states),minimum_capacity(steps,g,limited)<=cap)
                        s=(0.,float(cap))
                        for x in steps:
                            s=update(s,x,g,cap,limited)
                        self.assertEqual(s,(min(states),max(states)) if states else None)
                        if not limited:
                            self.assertEqual(first_exclusion(steps,g,cap)[0] is None,bool(states))

    def test_rational_extremes(self):
        for _ in range(40):
            q=[self.random_step() for j in range(6)]
            x=[Step(r.low,r.high,r.vmin+1,r.vmax+1,r.sink,r.hours) for r in q]
            result=solve(x,5)
            lows=[Fraction(0)]
            highs=[]
            for i in range(len(x)):
                for j in range(i+1,len(x)+1):
                    z=x[i:j]
                    lows.append(Fraction(sum(r.low-r.sink for r in z)-5,sum(r.vmax for r in z)))
                    highs.append(Fraction(sum(r.high for r in z)+5,sum(r.vmin for r in z)))
            self.assertAlmostEqual(result.low,float(max(lows)))
            self.assertAlmostEqual(result.high,float(min(highs)))
            a,b=result.upper_witness
            w=combine(x[a:b])
            self.assertAlmostEqual(w.high+5,result.high*w.vmin)

    def test_infeasibility_and_zero_exposure(self):
        x=Step(7,7,0,0,0,1)
        self.assertEqual(solve([x],4).low,inf)
        self.assertEqual(solve([x],4).high,inf)
        self.assertFalse(solve([x],4).feasible())
        self.assertEqual(solve([Step(-7,-7,0,0,0,1)],4).high,-inf)
        with self.assertRaises(ValueError):
            Step(-1,-2,1,2,0,1)
        with self.assertRaises(ValueError):
            solve([],1)

    def test_checkpoint_advantage_and_nonidentifiability(self):
        # Net terminal input zero. The last leg depletes the entire store
        # even without a load. Whole-file balance misses this constraint.
        x=[Step(100,100,4,4,0,1),Step(-100,-100,4,4,0,1)]
        self.assertEqual(solve(x,100).high,0.)
        self.assertEqual(solve([combine(x)],100).high,12.5)
        # Unknown arbitrary sinks can explain extra inflow with zero bypass.
        y=[Step(130,130,4,4,0,1)]
        self.assertEqual(solve(y,100).low,7.5)
        self.assertIsNotNone(update((0,100),y[0],0,100))
        self.assertIsNone(update((0,100),y[0],0,100,True))

    def test_physical_histories(self):
        for _ in range(50):
            cap=1100.
            store=self.rng.random()*cap
            g=self.rng.uniform(0,120)
            steps=[]
            for j in range(20):
                new=self.rng.random()*cap
                v=self.rng.uniform(.5,15)
                p=self.rng.uniform(0,20)
                q=new-store+p+g*v
                steps.append(Step(q-1,q+1,v-.1,v+.1,21.,1.))
                store=new
            self.assertTrue(solve(steps,cap).contains(g))
            peak=list(thresholds.peak_prefix(steps,cap))
            self.assertLessEqual(peak[-1],g+1e-8)
            self.assertEqual(peak,sorted(peak))

    def test_event_masks(self):
        for _ in range(80):
            episodes=[[self.random_step() for _ in range(2)] for k in range(5)]
            actual=events.budget(episodes,6,1.,3.)
            for k in range(1,6):
                permitted=[]
                for mask in product((0,1),repeat=k):
                    steps=[x for e in episodes[:k] for x in e]
                    loads=[1+2*m for m in mask for _ in range(2)]
                    states=enumerate_reach(steps,loads,6)
                    if states:
                        permitted.append(mask)
                self.assertEqual(actual[k-1],min(map(sum,permitted),default=None))
                fixed=events.forced(episodes[:k],6,1.,3.)
                if not permitted:
                    self.assertIsNone(fixed)
                else:
                    self.assertEqual(fixed,[j for j in range(k) if all(m[j] for m in permitted)])

    def test_exceptions_can_be_ambiguous(self):
        # Either episode can absorb enough loss. At least one must.
        x=Step(4,4,1,1,0,1)
        episodes=[[x],[x]]
        self.assertEqual(events.budget(episodes,6,0.,3.),[0,1])
        self.assertEqual(events.forced(episodes,6,0.,3.),[])


class Evidence(unittest.TestCase):
    @staticmethod
    def table(name):
        with (source.HERE/(name+'.csv')).open() as f:
            return list(csv.DictReader(f))

    def test_selection(self):
        files=source.manifest()
        self.assertEqual(len(files),65)
        self.assertEqual(len(set(x['sha256'] for x in files)),65)
        self.assertEqual(sum(x['cohort']=='transfer' for x in files),50)
        for x in files:
            self.assertEqual(int(x['rank'])-1,round((int(x['dates'])-1)*int(x['pos'])/6))
        self.assertEqual(sum(int(r['rows']) for r in self.table('integrity')),1280552)
        self.assertEqual(sum(int(r['repeats']) for r in self.table('integrity')),4)
        skipped={(int(m['cell']),int(m['pos'])) for m,r,a in study.records() if not m['eligible']}
        self.assertEqual(skipped,{(5,4),(5,5)})

    def test_no_label_scores(self):
        for _,rr in schedule.cui_data().items():
            blind=[{k:x for k,x in r.items() if k not in ('slot','shunt','group','cell')}
                   for r in rr]
            for mode in ('anonymous',False):
                self.assertEqual(schedule.cui_steps(rr,mode),schedule.cui_steps(blind,mode))

    def test_workbook_conclusions(self):
        d={r['group']:r for r in self.table('summary') if r['case']=='primary'}
        for key,expected in [('all',(63,61,53,3380,85)),('transfer',(50,48,42,2746,32))]:
            self.assertEqual(tuple(int(d[key][k]) for k in ('compatible','exclude_10',
                               'whole_exclude_10','pairs','pair_alerts')),expected)
        for meta,rr,a in study.records():
            if not meta['eligible']:
                continue
            self.assertAlmostEqual(sum(r['charge']-r['discharge'] for r in rr),
                                   a['counter_net_mAh'],places=6)
            steps=[study.bounds(r) for r in rr]
            direct=minimum_capacity(steps,10.)
            n=first_exclusion(steps,10.,1320.)[0]
            self.assertEqual(n is not None,direct>1320.)
            if n is not None:
                self.assertLessEqual(minimum_capacity(steps[:n-1],10.),1320.)
                self.assertGreater(minimum_capacity(steps[:n],10.),1320.)

    def test_alternating_limits(self):
        rows=[r for r in self.table('event_summary') if r['group']=='all'
              and float(r['factor'])==1.2 and float(r['extra_mAh'])==0
              and float(r['base'])==11]
        r,=rows
        self.assertEqual(tuple(int(r[k]) for k in ('cells','positive','scheduled_ok','forced',
                                  'forced_hits','minimum')), (55,52,55,26,26,58))
        prefixes=[r for r in self.table('peaks') if r['source']=='Cui']
        self.assertEqual(sum(bool(r['first_excess_episode']) for r in prefixes),8)
        self.assertEqual(sum(bool(r['first_11_episode']) for r in prefixes),52)

    def test_derived_artifacts(self):
        for module in (study,schedule,events,compare,thresholds,figure):
            module.verify()

    @unittest.skipUnless(os.getenv('CALCE_CS2'),'CALCE_CS2 enables 65 workbooks')
    def test_calce(self):
        extract.verify(os.environ['CALCE_CS2'])

    @unittest.skipUnless(os.getenv('CUI_SOURCE'),'CUI_SOURCE enables F16 phase replay')
    def test_cui(self):
        cui_source.verify(os.environ['CUI_SOURCE'])

    @unittest.skipUnless(os.getenv('FIRST_CLAIMS'),'FIRST_CLAIMS enables patent screen')
    def test_prior(self):
        claims.verify(os.environ['FIRST_CLAIMS'])


if __name__=='__main__':
    unittest.main()
