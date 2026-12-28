"""F16. Physical and algorithmic tests, standard library offline."""
import csv
from fractions import Fraction as Q
from itertools import combinations_with_replacement,product
from math import exp,log
import os
import random
import unittest
import robust
import validation as v
import replay
import readout
import figure
import pair_audit
from taper import Point, Span, relative_clock, curve_rejected, diagnostic, inequality


def simulate(modes,clock_scale,amplitude,g):
    def current(t):
        return 4.2*g+amplitude*sum(x*exp(-r*t/clock_scale) for x,r in modes)
    def time(i):
        a,b=0,1.e6
        assert current(a)>i>current(b)
        for _ in range(60):
            m=(a+b)/2
            if current(m)>i:
                a=m
            else:
                b=m
        return Point((a+b)/2,i,4.2)
    return Span(*(time(i) for i in (1.2,.9,.60)))


class Physics(unittest.TestCase):
    def test_transfer_mixtures(self):
        rng=random.Random(9)
        for j in range(120):
            modes=[(.4,10**rng.uniform(-4,-2)) for i in range(6)]
            g=1/rng.choice([10,20,30,50,100,400,900])
            theta=rng.uniform(.75,1.25)
            ref=simulate(modes,1,1,0)
            cur=simulate(modes,theta,rng.uniform(1,1.1),g)
            exact=relative_clock(ref,cur,g,di=0,dt=0,dv=0,dr=0)
            self.assertGreaterEqual(exact+1e-9,theta)
            self.assertFalse(curve_rejected(cur,round(1/g),True))
            if j<12:
                def noisy(p):
                    sign=lambda:rng.choice([-1,1])
                    return Point(p.t+sign(),p.i+.005*sign(),p.v+.003*sign())
                def probe(span):
                    return Span(*(noisy(p) for p in (span.h,span.m,span.l)))
                bound=relative_clock(probe(ref),probe(cur),g)
                self.assertTrue(bound is None or bound>=theta-1e-9)

    def test_tight_and_nonidentifiable(self):
        ref=simulate([(2,.001)],1,1,0)
        for r in (10,100,1000):
            cur=simulate([(2,.001)],1,1,1/r)
            vals=diagnostic(ref,cur,r)
            self.assertAlmostEqual(vals['scale_nominal'],1.)
            self.assertAlmostEqual(vals['single_mS'],1000/r)
            self.assertEqual(vals['violates_stress'],0)
            # Same two current readings can be explained with *zero* shunt
            # and a different time constant and intercept.
            self.assertAlmostEqual(cur.h.i*exp(-cur.duration/cur.tau()),cur.l.i)

    def test_rational_chord(self):
        self.assertFalse(inequality(Q(4),Q(2),Q(1),Q(1,2)))
        self.assertTrue(inequality(Q(4),Q(200001,100000),Q(1),Q(1,2)))
        for t in [0,10000]:
            s=Span(Point(t,1.2,4.2),Point(t+500,1.1,4.2),Point(t+600,.60,4.2))
            self.assertTrue(curve_rejected(s,0,True))
            self.assertTrue(curve_rejected(s,20,True))
        s=Span(Point(10,1.2,4.2),Point(400,.9,4.2),Point(1020,.60,4.2))
        self.assertFalse(curve_rejected(s,0,True))

    def test_closed_cycle_units(self):
        # Symmetric elapsed phases at 4 V. In 1 h the bypass draws 40 mAh.
        row=dict(charge_mAh=1020.,net_mAh=40.,counter_net_mAh=40.,volt_hours=4.,
                 active_h=1.,loaded_drop_mV=None,ratio=None)
        score=v.metrics(row,row)
        self.assertAlmostEqual(score['balance'],10.)
        row['net_mAh']+=20
        self.assertAlmostEqual(v.metrics(row,row)['balance'],15.)

    def test_common_scale(self):
        # Known bypass and a shared change in effective capacity. The initial
        # ordinary leg charges are allowed to differ from one another.
        gen=random.Random(61)
        for _ in range(200):
            a,b=gen.uniform(1,2)*1000,gen.uniform(1,2)*1000
            x,y=gen.uniform(1,8),gen.uniform(1,8)
            g=gen.uniform(0,80)
            lam=gen.uniform(.90,1.1)
            defect=gen.uniform(-.1,.1)
            q=a*lam+x*g
            d=b*(lam-defect)-y*g
            ref=dict(cell=1,slot=1000,shunt=0,charge_mAh=a,net_mAh=a-b,volt_hours=8.,
                     active_h=2.,charge_box_mAh=.2,load_box_mAh=.15,exposure_box_Vh=.025)
            r=dict(ref,truth=g,charge_mAh=q,net_mAh=q-d,volt_hours=x+y)
            exact=(q/a-d/b)/(x/a+y/b)
            for stress in [False,True]:
                interval,difference=pair_audit.pair_bounds(r,ref,stress)
                self.assertLess(pair_audit.distance(interval,exact),1e-9)
                self.assertLess(pair_audit.distance(difference,defect),1e-9)

    def test_oracle(self):
        rng=random.Random(12)
        for _ in range(12):
            x=[dict(loss=rng.randrange(6),truth=rng.choice([0,5,11])) for i in range(16)]
            levels=sorted(set(r['loss'] for r in x))
            def err(y):
                fit=dict(zip(levels,y))
                return sum(abs(r['truth']-fit[r['loss']]) for r in x)/len(x)
            truth=min(err(y) for y in combinations_with_replacement([0,5,11],len(levels)))
            self.assertAlmostEqual(truth,v.oracle(x))


class Challenge(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows=v.records()
        cls.held=v.sample('CC811',cls.rows)
        cls.other=v.sample('CC523',cls.rows)

    def test_blind_features(self):
        # The bypass label, slot, clock origin, inter-phase gap, test index
        # and presence of the anomaly flags may not enter any classifier.
        for r in self.held:
            ref=next(a for a in self.held if a['cell']==r['cell'] and
                     a['slot']==1000 and not a['shunt'])
            x=dict(r,slot=11,truth=-1,shunt=2,cell=-3,start_zero=98,
                   gap_s=9000,violates_stress=25,scale_upper=888)
            before=v.metrics(r,ref)
            after=v.metrics(x,ref)
            self.assertEqual(before,after)

    def test_split(self):
        all_files=replay.manifest()
        self.assertEqual(len(set(r['file'] for r in all_files)),1568)
        self.assertEqual(len(set(r['sha256'] for r in all_files)),1565)
        self.assertEqual(len(set(r['sha256'] for r in all_files if not r['exclude'])),1565)
        self.assertEqual(set(x['cell'] for x in self.held),{1,6,9,10,12,13,16,17,31,32})
        counts=v.audit(self.held)
        self.assertEqual((counts['normal_common'],counts['strong_common'],counts['weak_common']),(130,50,80))
        self.assertEqual((counts['normal_zero_origin'],counts['strong_zero_origin'],counts['weak_zero_origin']),(0,50,90))
        self.assertEqual(len(v.records('random_')),28)

    def test_screening(self):
        cuts={k:c for name,k,c in v.operating_points(self.rows) if name=='p99'}
        self.assertAlmostEqual(cuts['combined'],4.02732991)
        combined=v.screening(self.held,'combined',cuts['combined'])
        self.assertEqual([combined[k+'_alerts'] for k in ('normal','strong','weak')],[1,45,5])
        other=v.screening(self.other,'combined',cuts['combined'])
        self.assertEqual(other['normal_alerts'],25)
        # Swapping all challenge outcomes must leave thresholds unchanged.
        alternative=[dict(x,combined=999,shunt=1) if x['group']!='CC811_fit' else x for x in self.rows]
        self.assertEqual(list(v.operating_points(self.rows)),list(v.operating_points(alternative)))

    def test_sizing(self):
        for group,mae,oracle in [(self.held,2.58751458,11/3),(self.other,1.69570191,37/6)]:
            strong=[r for r in group if r['dose']=='strong']
            self.assertAlmostEqual(v.oracle(strong),oracle)
            self.assertAlmostEqual(sum(abs(r['balance']-r['truth']) for r in strong)/len(strong),mae)
            lower,upper=robust.extremes([robust.band(r,.001,.003,0) for r in strong])
            self.assertLess(upper,lower)
            self.assertAlmostEqual(lower,oracle)

    def test_layer_bound(self):
        # Under arbitrary interval endpoints, an oracle using the selected
        # true losses cannot beat the threshold-integral lower bound.
        boxes=[((1.,2.),(3.,4.),(-1.,2.)),((3.,4.),(1.,2.),(1.,4.)),
               ((4.,5.),(0.,1.),(1.,3.))]
        lo,hi=robust.extremes(boxes)
        self.assertGreater(lo,0)
        for bits in product((0,1),repeat=9):
            triples=[tuple(v[bit] for v,bit in zip(q,bits[3*j:3*j+3])) for j,q in enumerate(boxes)]
            data=[dict(loss=x,truth=y) for x,y,z in triples]
            self.assertGreaterEqual(v.oracle(data)+1e-10,lo)
            self.assertLessEqual(sum(abs(y-z) for x,y,z in triples)/3,hi+1e-10)

    def test_order_and_references(self):
        details=robust.clocks()
        full=[dict(x,**details[x['cell'],x['slot'],x['shunt']]) for x in self.held]
        contrasts=list(robust.contrasts(full))
        self.assertEqual(len(contrasts),10)
        self.assertGreater(min(r['lower_interpolation'] for r in contrasts),6.)
        # Independent affine histories in each arm cancel.
        shifted=[dict(r,balance=r['balance']+(10+3*r['slot'])*(1+r['shunt'])) for r in full]
        for a,b in zip(contrasts,robust.contrasts(shifted)):
            self.assertAlmostEqual(a['contrast'],b['contrast'])
        result=next(r for r in pair_audit.rows() if r['group']=='CC811' and r['dose']=='strong')
        self.assertGreater(result['scaled_mae_low'],4.48)
        self.assertEqual(result['stress_incompatible'],23)

    def test_all_tables(self):
        v.verify()
        robust.verify()
        pair_audit.verify()
        self.assertEqual((v.HERE/'measurement.svg').read_text(),figure.svg())

    @unittest.skipUnless(os.getenv('CUI_SOURCE'),'CUI_SOURCE enables anonymous replay')
    def test_anonymous(self):
        from pathlib import Path
        folder=Path(os.environ['CUI_SOURCE'])
        rows=self.held+self.other
        count=0
        for m in replay.manifest():
            cell=int(m['cell'])
            if m['group'] not in ('CC811','CC523'):
                continue
            if m['slot']!='1000' and not (m['slot']=='20' and m['shunt']=='1'):
                continue
            phases=list(replay.phases(m['file'],replay.read_bytes(folder,m)))
            if not int(m['shunt']):
                base=phases
                continue
            # Distinct arbitrary phase origins, no identifier, zeroed counters.
            def mask(p):
                t,i,q,u=p
                return t-t[0]+700,i,q*0,u
            answer=readout.readout(*map(mask,phases),*map(mask,base),2.4 if cell>32 else 2.7)
            cached=next(r for r in rows if r['cell']==cell and r['shunt'] and r['slot']==int(m['slot']))
            for k,obs in answer.items():
                self.assertAlmostEqual(obs,cached[k],places=5)
            count+=1
        self.assertEqual(count,28)

    @unittest.skipUnless(os.getenv('CUI_SOURCE'),'CUI_SOURCE enables full raw replay')
    def test_sources(self):
        replay.verify(os.environ['CUI_SOURCE'])


if __name__=='__main__':
    unittest.main()
