"""No network, no edits. Set F19_CONTROL for original document replay."""
import hashlib
import itertools
from math import exp, log
import os
from pathlib import Path
import random
import unittest

import endpoint as ep
from sources import read, verify, extract, HERE
import run
from screen_wash import tags


class Release(unittest.TestCase):
    def test_pair_formula_and_witness(self):
        # Independently evaluate two-component realizations, one instantaneous.
        T=200
        for s,t,H,a,b in [(5,15,60,43.7,50.39),(7,17,33,51,69),
                          (10,60,120,47,47),(2,3,21,199.9,199.99)]:
            if b>T*(1-(1-a/T)**(t/s)):
                with self.assertRaises(ep.Inconsistent):
                    ep.pair_lower(s,t,H,T,(a,a),(b,b))
                continue
            lower,x,y,u=ep.pair_lower(s,t,H,T,(a,a),(b,b))
            k=log((T-x)/(T-y))/(t-s)
            mass=(T-x)*exp(k*s)
            self.assertLessEqual(mass,T+1e-9)
            f=lambda time:T-mass*exp(-k*time)
            self.assertAlmostEqual(f(H),u)
            self.assertAlmostEqual(f(t)/f(H),lower)

    def test_pair_envelope_grid(self):
        for A,B in [((20,55),(25,75)),((8,32),(22,64)),((25,70),(37,69))]:
            result=ep.pair_lower(1,3,8,100,A,B)
            minimum=1.
            for j in range(1,501):
                x=j/500
                for i in range(501):
                    m=i/5
                    a,b=100-m*x,100-m*x**3
                    if A[0]<=a<=A[1] and B[0]<=b<=B[1]:
                        minimum=min(minimum,b/(100-m*x**8))
            self.assertLessEqual(result[0],minimum+1e-12)
            self.assertLess(minimum-result[0],.006)

    def test_empirical_false_stop(self):
        a,b,c=131.094,145.956,144.531
        lo,_,_,upper=ep.pair_lower(15,20,60,2600,(b-1,b+1),(c-1,c+1))
        self.assertAlmostEqual(lo,.96939138,7)
        self.assertLess(upper,151)
        self.assertLess((c+1)/(181.376-1),.81)
        for d in (.7125,.8,1,1.28):
            self.assertEqual(ep.check_prefix([(10,a-d,a+d),(15,b-d,b+d),(20,c-d,c+d)]),
                             'increment_moment')
        self.assertLess(ep.pair_lower(15,20,60,178,(b-1.28,b+1.28),(c-1.28,c+1.28))[0],.95)

    def test_hermite_exact(self):
        x,y=ep.Q('.17'),ep.Q('.91')
        for N in (4,5,8,12,30):
            p=ep.minorant(x+y,x*y,N)
            r=lambda z:z**N-sum(v*z**i for i,v in enumerate(p))
            for z in [x,y]:
                self.assertEqual(r(z),0)
                self.assertEqual(sum(i*p[i]*z**(i-1) for i in (1,2,3)),N*z**(N-1))
            for j in range(41):
                self.assertGreaterEqual(r(ep.Q(j)/40),0)

    def test_many_mixtures(self):
        rng=random.Random(19)
        for _ in range(60):
            grid=[(ep.Q(rng.randint(0,100))/100,rng.randint(1,10)) for _ in range(5)]
            T=sum(v for _,v in grid)+4
            f=lambda j:sum(v*(1-x**j) for x,v in grid)
            abc=[f(j) for j in (1,2,3)]
            val,tight=ep.three_lower(T,abc)
            self.assertTrue(tight)
            self.assertLessEqual(val,f(3)/f(12))
            w=ep.witness(T,abc)
            for j,truth in zip((0,1,2,3,12),[0,*abc,f(3)/val]):
                self.assertAlmostEqual(sum(v*(1-x**j) for x,v in w),float(truth),7)
            points=[(j,float(f(j))-.0001,float(f(j))+.0001) for j in range(1,8)]
            self.assertEqual(ep.check_prefix(points),'pass')

    def test_robust_ratio(self):
        _,values,_,_=list(run.examples())[-1]
        val,tight=ep.three_lower(200,values,ep.Calibration(.0005,.02,.05))
        self.assertTrue(tight)
        actual=1
        for a,b,c,d,e in itertools.product((-1,1),repeat=5):
            xyz=[(x*(1+.0005*y)-.05*d)/(1+.02*e) for x,y in zip(values,(a,b,c))]
            try:
                w=ep.witness(200,xyz)
            except ep.Inconsistent:
                continue
            actual=min(actual,xyz[2]/sum(m*(1-u**12) for u,m in w))
        self.assertAlmostEqual(float(val),actual,10)

    def test_twin_and_latency(self):
        first,(a,b,c),z,L=list(run.examples())[0]
        lower,_=ep.three_lower(200,[a,b,c])
        self.assertAlmostEqual(c/z,.98)
        self.assertLess(float(lower),.84)
        _,abc,z,L=list(run.examples())[-1]
        def study(err,delay):
            return ep.assess((5,10,15),abc,L,200,ep.Calibration(err,.02,.05),
                             ep.Calibration(.005,.02,.05),60,delay,qualified=True)
        self.assertTrue(study(.0005,0)[3])
        self.assertFalse(study(.001,0)[3])
        self.assertFalse(study(.0005,1)[3])

    def test_stages_independent_closure(self):
        k=ep.Liquor()
        _,abc,z,L=list(run.examples())[-1]
        concentrations=k.report(abc)
        filt=0
        for j,c in enumerate(concentrations):
            filt+=c*(4.75 if j==0 else 5.)
            self.assertAlmostEqual(filt+.25*c,abc[j],9)
        # Independently assign element errors and held amounts.
        W=[8.741559896,1.522879884,.239183395]
        Li=[29.011666788,5.419238847,4.295789897]
        def probe(k):
            return ep.repeated_assess(W,Li,k,200,ep.Calibration(.01,.02,.01),
                                      ep.Calibration(.005,.02,.01),qualified=True)
        good=probe(ep.Dilution(5,.25,.02,0,.01))
        self.assertTrue(good[3])
        self.assertAlmostEqual(float(good[0]),.950364,6)
        self.assertFalse(probe(ep.Dilution(5,.25,.02,0,.02))[3])
        test=probe(ep.Liquor(5,.25,.02,.05))
        self.assertFalse(test[3])
        max_R=-1e9
        for signs in itertools.product((-1,1), repeat=15):
            g,h,b,d=signs[:4]
            w=[(x*(1+.01*s)+.01*b)/(1+.02*g) for x,s in zip(W,signs[4:7])]
            l=[(x*(1+.005*s)+.01*d)/(1+.02*h) for x,s in zip(Li,signs[7:10])]
            v=[5+.02*s for s in signs[10:13]]
            held=[0]+[.25+.05*s for s in signs[13:]]+[0]
            r=sum((v[j]+held[j]-held[j+1])*(l[j]-2*w[j]) for j in range(3))
            max_R=max(max_R,r)
        self.assertAlmostEqual(float(test[2]),max_R,9)

    def test_low_hold_design(self):
        # Check enclosure of wet and dry conventions independently.
        values=[float(r['water_cake_pct']) for r in read('oda.csv')]
        self.assertEqual(values,[5.1,5.,5.1,4.9,4.9])
        r=next(r for r in read('cake.csv') if r['x']=='0.13' and r['hold_mode']=='low')
        low=float(r['h_basis_lo'])
        high=float(r['h_basis_hi'])
        for w,scale,density,solids in itertools.product((.0485,.0515),(.96,1.01),(.99,1.02),(0,.02)):
            for ratio in (w,w/(1-w)):
                liquid=scale*ratio/((1-solids)*density)
                self.assertLessEqual(low-1e-8,liquid)
                self.assertGreaterEqual(high+1e-8,liquid)
        self.assertAlmostEqual(float(r['W_min_share']),.9523808,7)
        self.assertEqual([r['eligible'] for r in read('cake.csv') if r['x']=='0.13'
                          and r['hold_mode']=='low' and float(r['W_each_err'])==.01],['1','1','0','0'])

    def test_fail_closed(self):
        for fn in (lambda:ep.pair_lower(1,2,3,10,(1,1),(3,4)),
                   lambda:ep.three_lower(100,(20,31,31)),
                   lambda:ep.three_lower(100,(10,9,30)),
                   lambda:ep.three_lower(100,(10,14,17),ep.Calibration(.1,.02,9)),
                   lambda:ep.three_lower(100,(12,16,18),N=3),
                   lambda:ep.assess((4,10,15),[10,14,17],25,100,ep.Calibration(),ep.Calibration(),
                                    60,0,qualified=True),
                   lambda:ep.repeated_assess([],[],ep.Liquor(),100,None,None,qualified=False),
                   lambda:list(ep.Liquor(5,.25,0,.3).corners())):
            with self.assertRaises(ep.Inconsistent):
                fn()


class Evidence(unittest.TestCase):
    def test_source_values(self):
        r=read('al_gates.csv')
        self.assertEqual([x['id'] for x in r if x['sweep']=='minutes' and x['plus_floor']=='1'],['E8'])
        self.assertEqual([x['id'] for x in r if x['sweep']=='water' and x['plus_floor']=='1'],['E19','E8'])
        e=next(r for r in read('al_balance.csv') if r['id']=='E8')
        self.assertAlmostEqual(float(e['min_NiCo_loss_pct_if_equal_removal']),1.86378,5)
        q=next(r for r in read('hong_effects.csv') if r['contrast']=='interaction'
               and r['variable'].startswith('conditional'))
        self.assertAlmostEqual(float(q['delta']),.96*215.2-.95*216.5-.87*209.8+.89*210.5)
        self.assertAlmostEqual(float(q['print_low']),1.2925)
        self.assertAlmostEqual(float(q['max_extra_relative_error_same_sign']),.00165252,8)
        for x in read('xu.csv'):
            if int(x['min'])>0:
                self.assertLess(abs(float(x['min'])/float(x['t_over_qt_min_g_mg'])
                                    -float(x['Li_uptake_mg_g'])),.000006)
        self.assertEqual(len(read('conductivity.csv')),19)
        self.assertEqual(len(read('goshima.csv')),18)
        self.assertEqual(len(read('claims.csv')),353)
        self.assertIn('element',tags('wash of positive electrode','residual lithium after washing'))
        for r in read('source_hashes.csv'):
            if r['source'].startswith('../'):
                self.assertEqual(hashlib.sha256((HERE/r['source']).read_bytes()).hexdigest(),r['sha256'])

    def test_regeneration(self):
        verify(run.outputs())

    @unittest.skipUnless(os.environ.get('F19_CONTROL'),'optional source cache')
    def test_originals(self):
        verify(extract(Path(os.environ['F19_CONTROL'])))


if __name__=='__main__':
    unittest.main()
