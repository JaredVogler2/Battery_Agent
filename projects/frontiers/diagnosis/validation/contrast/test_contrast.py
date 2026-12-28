"""Offline replay, synthetic controls, exact finite enumeration and optional source checks."""
import itertools
import math
import os
from pathlib import Path
import random
import subprocess
import sys
import unittest

import analysis as a
import extract_contrast as source
import instrument as ins
import occupancy
import reference
import responsive
import shift
import signed
import drift_guard
import contrast_figure as chart


class Contrast(unittest.TestCase):
    def test_pins_and_coverage(self):
        a.run({'inputs':source.pinned()},False)
        raw,coarse=a.profiles()
        self.assertEqual(len(raw),532)
        self.assertEqual(set(raw),set(coarse))
        for key,m in raw.items():
            self.assertEqual(set(ins.LEVELS),set(m))
            self.assertEqual(len([x for x in coarse[key] if 3.5<=x<=4.]),11)
        prior={(int(r['cell']),int(r['cycle'])):float(r['voltage'])
               for r in a.read('../intervention/readout') if r['first_test']=='2'}
        for r in a.read('episode'):
            k=int(r['cell']),int(r['cycle'])
            self.assertLess(abs(prior[k]-float(r['first_clock35'])),1e-5)

    def test_table_replay(self):
        chart.report()
        for fn in (a.generate,reference.report,occupancy.report,shift.report,responsive.report,
                   signed.report,drift_guard.report):
            with self.subTest(module=fn.__module__):
                a.run(fn(),False)

    def test_step_and_time_origin(self):
        t,v=[],[]
        for i,volts in enumerate([4.10,3.94,3.80,3.63,3.45]):
            for seconds,loss in ((0,0),(1,.16),(31,0),(130,0),(130,.02),(151,.02)):
                t.append(350*i+seconds)
                v.append(volts-loss)
        x=ins.summarize(t,v)
        self.assertEqual(x,ins.summarize([q+135 for q in t],v))
        self.assertAlmostEqual(ins.segment(x,x,720)['raw_mS'],0.)
        self.assertIsNone(ins.segment(x,ins.summarize(t[:10],v[:10]),720))
        self.assertRaises(ValueError,ins.summarize,t[::-1],v)
        self.assertRaises(ValueError,ins.summarize,t,v[:-1])
        self.assertRaises(ValueError,ins.estimate,x,x,-1)

    def test_offset_and_return(self):
        # Synthetic matched states. A constant change to all reference times
        # would foil a clock starting from zero. No pulse correction needed.
        m=640.
        def trace(g,start):
            out={}
            for i,v in enumerate(ins.LEVELS):
                h=(start+i*100)/(m+3.7*g)
                out[v]=ins.Landmark(v,h,3.7*h,.1,0.)
            return out
        x,y=trace(0,850.),trace(30.,600.)
        self.assertAlmostEqual(ins.segment(x,y,m)['raw_mS'],30.)
        self.assertAlmostEqual(ins.segment(y,x,m,bidirectional=True)['raw_mS'],-30.)
        self.assertAlmostEqual(ins.estimate(x,y,m,ohm=0.)['raw_mS'],30.)
        z=trace(50.,600.)
        # The ordinary-end assumption fails when both loads are active.
        g=ins.segment(y,z,m,bidirectional=True)['raw_mS']
        self.assertAlmostEqual(g,20.*m/(m+3.7*30))

    def test_exhaustive_duty(self):
        rng=random.Random(276)
        for _ in range(300):
            m=rng.randint(1,5)
            a=[rng.randint(-5,5) for i in range(m)]
            b=[v+rng.randint(0,3) for v in a]
            c=[rng.randint(0,4) for i in range(m-1)]
            paths=[x for x in itertools.product(*(range(u,v+1) for u,v in zip(a,b)))
                   if all(0<=v-u<=d for u,v,d in zip(x,x[1:],c))]
            actual=occupancy.feasible(a,b,c)
            if not paths:
                self.assertIsNone(actual)
                continue
            spans=[x[-1]-x[0] for x in paths]
            for n,limit in enumerate([min(spans),max(spans)]):
                self.assertEqual(limit,actual[n])
                self.assertIn(tuple(actual[n+2]),paths)
        self.assertRaises(ValueError,occupancy.feasible,[1],[0],[])

    def test_shift_fit(self):
        rng=random.Random(27)
        for _ in range(100):
            n=6
            j=list(range(n))
            p=[rng.randint(-3,4) for i in j]
            d=[rng.randint(-7,7) for i in j]
            g=rng.randint(0,5)
            e=[u-g*t for u,t in zip(d,j)]
            # Independent primal minimization. Width is piecewise linear in lambda.
            k=[0.]+[(u-v)/(x-y) for u,x in zip(e,p) for v,y in zip(e,p) if x!=y]
            best=min((max(r)-min(r))/2 for b in k
                     for r in [[u-b*x for u,x in zip(e,p)]])
            w=list(shift.reduced(j,d,p))
            self.assertAlmostEqual(best,shift.needed(w,g)[0])
            result=shift.interval(w,best)
            self.assertIsNotNone(result)
            self.assertLessEqual(result[0],g+1e-8)
            self.assertGreaterEqual(result[1],g-1e-8)
            z=reference.exact(j,p)
            bound=max(abs(t) for _,_,t in w)
            if bound<1e-10:
                self.assertIsNone(z)
            else:
                self.assertAlmostEqual(sum(z),0.)
                self.assertAlmostEqual(ins.inner(z,p),0.)
                self.assertAlmostEqual(ins.inner(z,j),1.)
                self.assertAlmostEqual(sum(map(abs,z)),1./bound)

    def test_profile(self):
        # One cap forces lambda into a subinterval. Check witnesses directly.
        raw,_=a.profiles()
        for c,n in ((46,22),(53,24),(50,28),(37,2)):
            _,_,j,d,p=ins.terms(raw[c,n-1],raw[c,n],a.scale(c),4.,3.5,True)
            caps=[a.truth(n)*(v-u) for u,v in zip(j,j[1:])]
            lo=[x-30. for x in d]
            hi=[x+30. for x in d]
            for tol in (0.,.02,.1,.25):
                pl,pu=[x*(1-tol) for x in p],[x*(1+tol) for x in p]
                r=responsive.profile(lo,hi,caps,pl,pu)
                if not r:
                    continue
                for s,l,path in zip(r[:2],r[2:4],r[4:]):
                    self.assertAlmostEqual(s,path[-1]-path[0])
                    for x,u,v,y,z in zip(path,lo,hi,pl,pu):
                        self.assertLessEqual(u-max(l*y,l*z),x+1e-7)
                        self.assertGreaterEqual(v-min(l*y,l*z),x-1e-7)
                    self.assertTrue(all(-1e-7<=v-u<=cap+1e-7
                                        for u,v,cap in zip(path,path[1:],caps)))

    def test_headlines(self):
        guard=next(r for r in a.read('guard') if r['criterion']=='NCM811'
                   and r['cohort']=='life' and r['rule']=='meter')
        self.assertEqual([int(guard[k]) for k in ('flagged','used','FP')],[28,5041,1])
        picks=[r for r in a.read('duty') if r['mode']=='central' and
               r['relative_p']=='0.0' and r['max_abs_lambda_per_mS']=='inf']
        self.assertEqual(len(picks),532)
        self.assertEqual([(r['cell'],r['cycle']) for r in picks if float(r['maximum'])<.99999],
                         [('46','22')]*2)
        meter=next(r for r in picks if r['cell']=='46' and r['cycle']=='22' and r['method']=='meter')
        self.assertAlmostEqual(float(meter['maximum']),.425370897)
        case=next(r for r in a.read('collision') if r['ordinary']=='21')
        self.assertEqual(case['n_compared'],case['n_ordinary'])
        self.assertLessEqual(float(case['voltage_max_mV']),2.8)
        self.assertLessEqual(float(case['mean_max_mV']),1.17)
        self.assertLessEqual(float(case['time_max_s']),1.)
        r=next(r for r in a.read('direction') if r['group']=='combined'
               and r['test']=='adjacent' and r['method']=='voltage35')
        self.assertEqual([int(r[k]) for k in ('n','high','FP','FN','FP7','FN7')],
                         [513,171,0,29,1,4])
        cases=[r for r in a.read('changes') if r['test'] in ('rise','fall')
               and abs(float(r['target']))>=10]
        self.assertEqual(len(cases),171)
        ids={r['cell'] for r in cases}
        self.assertEqual(len(ids),19)
        for c in ids:
            def loss(k):
                return sum(abs(float(r[k])-float(r['target'])) for r in cases if r['cell']==c)
            self.assertLess(loss('voltage35'),loss('clock'))

    @unittest.skipUnless(os.getenv('CUI_SOURCE'),'optional Cui source directory')
    def test_raw(self):
        subprocess.run([sys.executable,'-B',str(source.HERE/'extract_contrast.py'),
                        os.environ['CUI_SOURCE']],check=True)


if __name__=='__main__':
    unittest.main()
