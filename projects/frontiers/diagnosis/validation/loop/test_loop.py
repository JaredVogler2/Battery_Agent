"""Offline tests for the charging audit and switch-count certificates."""
import csv
from itertools import product
from math import inf
import os
from pathlib import Path
from random import Random
import unittest

import audit
import compare
import loop_plot
import correction
import integrate
import paths
import resolution
import switch

HERE=Path(__file__).resolve().parent


def rows(name):
    with (HERE/(name+'.csv')).open() as f:
        return list(csv.DictReader(f))


class TestCalibration(unittest.TestCase):
    def test_inputs_and_aggregation(self):
        compare.verify()
        correction.verify()
        data=compare.read()
        self.assertEqual(len(data),1567)
        comparisons=list(compare.comparisons(data))
        self.assertEqual(len(comparisons),1511)
        self.assertTrue(all(r['ref']%2 and r['ref']<r['cycle'] for r in comparisons))
        self.assertTrue(all(r['cell']!=45 for r in comparisons))
        self.assertEqual(15,next(r['ref'] for r in comparisons if r['cell']==30 and r['cycle']==18))
        for r in comparisons:
            if 'DST' not in r['protocol']:
                continue
            self.assertAlmostEqual(r['return'],(r['dq_in']+r['dq_out'])/(r['j_in']+r['j_out']))
        self.assertEqual(1,sum(r['protocol']=='DST811' and r['method']=='time' and
                               r['FP']=='0' and r['miss']=='12' for r in rows('scores')))

    def test_peer_counts(self):
        table=rows('constraints')
        g=[float(r['charge3500_cost']) for r in table if r['cycle']=='24' and r['cell']!='53']
        self.assertEqual(len(g),18)
        self.assertAlmostEqual(max(g),27.717,places=3)
        self.assertTrue(7.45<min(g))
        h=[float(r['charge3500_cost']) for r in table if (r['cell'],r['cycle'])
           not in [('53','24'),('46','22')]]
        self.assertEqual(len(h),511)
        self.assertEqual([sum(x>v for x in h) for v in (33.30618,10.21796,7.44397)],[4,100,148])

    @unittest.skipUnless(os.environ.get('CUI_SOURCE'),'set CUI_SOURCE for original waveforms')
    def test_raw(self):
        import moments
        path=Path(os.environ['CUI_SOURCE'])
        integrate.write_or_check('landmarks.csv',integrate.records(path),False)
        integrate.write_or_check('moments.csv',moments.recover(path),False)


class TestCounts(unittest.TestCase):
    def test_exact_bounds(self):
        audit.verify()
        for stress,clock,cost in [(False,False,33.306180105),(True,False,7.44396877470),
                                  (False,True,32.73699264)]:
            arr=audit.source(stress=stress,clock=clock)
            items=list(audit.enum_one(arr,audit.GMIN))
            self.assertEqual(len(items),22)
            self.assertAlmostEqual(float(min(r[2] for r in items)),cost,places=8)
            if stress:
                with self.assertRaises(ValueError):
                    audit.nine(arr)
                continue
            e,lo,hi,w=audit.nine(arr)
            self.assertGreater(lo,hi)
            self.assertEqual(9,sum(r['switch_Vh'] is not None for r in w))
            self.assertAlmostEqual(float(e),3.283487466 if clock else 3.104155281)
            self.assertAlmostEqual(max(abs(r['residual']) for r in w),float(e))

    def test_plot(self):
        self.assertEqual(loop_plot.figure(),(HERE/'switches.svg').read_text())

    def test_solver_table(self):
        paths.verify()
        table=rows('milp')
        for clock in (0,1):
            costs=[float(r['error_mAh']) for r in table if int(r['clock'])==clock]
            self.assertEqual(len(costs),11)
            self.assertTrue(all(a>b for a,b in zip(costs,costs[1:])))
            arr=audit.source(clock=clock)
            self.assertAlmostEqual(costs[1],float(min(r[2] for r in audit.enum_one(arr,audit.GMIN))),5)
            self.assertAlmostEqual(costs[9],float(audit.nine(arr)[0]),5)
            self.assertAlmostEqual(costs[-1],0.,5)
            ref=compare.read()
            x,y,p=paths.series(ref[53,23],ref[53,24],1000/31.5,meter=not clock)
            for k in range(4):
                self.assertAlmostEqual(switch.best(x,y,p,k,'active').error,costs[k],5)
            self.assertLess(paths.constant(x,y)[0],costs[9])

    def test_widening(self):
        resolution.verify()
        for cell,n,ohm in [(53,24,30),(46,22,50)]:
            runs=resolution.inputs()
            a,b=[resolution.increments(runs[cell,k],0,0) for k in (n-1,n)]
            v,w=resolution.certificate(a,b,ohm,inf)
            self.assertGreater(v,w)
            if cell==53:
                self.assertAlmostEqual(w,31.33773937)
            for k in (n-1,n):
                arr=runs[cell,k]
                # Compare central marker values from separate raw-data extraction.
                for r in rows('../contrast/landmarks'):
                    if (int(r['cell']),int(r['cycle']))!=(cell,k):
                        continue
                    a=resolution.mark(arr,float(r['level']))
                    self.assertAlmostEqual((a.qlo+a.qhi)/2,float(r['d']),5)
                    self.assertAlmostEqual((a.jlo+a.jhi)/2,float(r['j']),6)
        lower={(r['bias_mV'],r['same_bias']):float(r['one_switch_lower'])
               for r in rows('resolution') if r['cell']=='53' and r['cap']=='inf' and r['total_mV']=='3'}
        self.assertLess(lower['2.5','1'],27.71)
        self.assertGreater(lower['2.6','1'],27.72)
        self.assertGreater(lower['0','0'],10.)
        self.assertLess(lower['3','0'],23.)

    def test_fit_reconstruct(self):
        rng=Random(124)
        for m in range(1,5):
            x=[i*i/3 for i in range(m+1)]
            q=[rng.uniform(-1,1) for _ in x]
            rad=[rng.random()/10 for _ in x]
            p=[rng.uniform(1,2) for _ in x]
            seen=set()
            for k in range(2*m+1):
                for s,u in switch.paths(m,k):
                    self.assertNotIn((s[0],u),seen)
                    seen.add((s[0],u))
                    for mode in ('none','static','active'):
                        a=switch.fit(x,q,p,s,u,mode,1.7,rad)
                        self.assertEqual(len(a.transitions),k)
                        if mode=='active':
                            self.assertGreaterEqual(a.coefficient,0.)
                        self.assertLessEqual(abs(a.coefficient),1.7)
                        for i,(level,v) in enumerate(zip(a.levels,q)):
                            factor=s[i] if mode=='active' else 1.
                            self.assertLessEqual(abs(v-level-factor*a.coefficient*p[i]),
                                                 a.error+rad[i]+1.e-10)
                            delta=0.
                            previous=x[0]
                            state=s[0]
                            for event in (*a.transitions,x[-1]):
                                if event>x[i]:
                                    break
                                self.assertGreaterEqual(event,previous-1.e-10)
                                delta+=state*(event-previous)
                                previous=event
                                state=1-state
                            delta+=state*(x[i]-previous)
                            self.assertAlmostEqual(delta,level-a.levels[0])
            self.assertEqual(len(seen),2*3**m)

    def test_hull_vs_all_vertices(self):
        rng=Random(77)
        for _ in range(150):
            lines=[(rng.randrange(-5,6),rng.randrange(-5,6)) for _ in range(8)]+[(0,0)]
            lo,hi=sorted([rng.uniform(-4,4) for _ in range(2)])
            cuts=[(b-d)/(c-a) for (a,b),(c,d) in product(lines,repeat=2) if a!=c]
            expected=min(max(a*x+b for a,b in lines) for x in [lo,hi,*cuts] if lo<=x<=hi)
            self.assertAlmostEqual(switch.minimum(lines,lo,hi)[0],expected)

    def test_straight(self):
        # The continuous optimum is attained when each piece uses its full
        # variation and the slower slope gets the extra piece when k is even.
        for n in range(1,8):
            for a in (.1,.3,.5):
                e=switch.straight(a,12.,n-1)
                spans=[2*e/(a if i%2==0 else 1-a) for i in range(n)]
                self.assertAlmostEqual(sum(spans),12.)
                self.assertAlmostEqual(switch.straight(1-a,12.,n-1),e)
        self.assertEqual(switch.straight(1,3,2),0.)
        with self.assertRaises(ValueError):
            switch.best([1,1],[0,1],[0,0],1)
        with self.assertRaises(ValueError):
            switch.best([1,2],[0,1],[0,0],3)


if __name__=='__main__':
    unittest.main()
