"""Quick standard-library checks. Set FULL=1 to also regenerate the longer tables."""
import csv
from fractions import Fraction as F
from hashlib import sha256
import io
import json
from math import asinh,sinh,cos,pi,sqrt,tanh
import os
from pathlib import Path
import random
import unittest

import assay
import bench
import differential
import guarantee
import inverse_proof
import passive
import path_model as model
import reach
import replay

HERE=Path(__file__).resolve().parent


def table(path):
    with (HERE/path).open() as f:
        return list(csv.DictReader(f))


def saved(name):
    return json.loads((HERE/(name+'.json')).read_text())


def integrate(x,k,m,d=0,n=128):
    """Independent RK4 BVP on physical overpotential. d shifts the zero-flux point.

    eta is in thermal volts. w is the dimensionless cumulative sheet current.
    """
    def advance(eta,end):
        h=end/n
        a=k*m*m
        b=x/k
        current=0.
        for j in range(n):
            l1=a*current
            q1=b*sinh(eta)
            l2=a*(current+h*q1/2)
            q2=b*sinh(eta+h*l1/2)
            l3=a*(current+h*q2/2)
            q3=b*sinh(eta+h*l2/2)
            l4=a*(current+h*q3)
            q4=b*sinh(eta+h*l3)
            eta+=h*(l1+2*l2+2*l3+l4)/6
            current+=h*(q1+2*q2+2*q3+q4)/6
        return current,eta,b*sinh(eta)
    lo,hi=0.,asinh(k/x)
    for j in range(46):
        mid=(lo+hi)/2
        if advance(mid,(1+d)/2)[0]+advance(mid,(1-d)/2)[0]>1:
            hi=mid
        else:
            lo=mid
    return lambda t: advance((lo+hi)*.5,t)


class TestReturnPath(unittest.TestCase):
    def test_pins(self):
        for row in table('pins.csv'):
            self.assertEqual(sha256((HERE/row['cache']).read_bytes()).hexdigest(),row['sha256'])
        rows=table('../measurements.csv')
        self.assertIn(model.SHEET,[float(r['sheet_ohm']) for r in rows if r['nm']=='57'])
        self.assertAlmostEqual(model.RHO,saved('../measured')['symmetric'][2]['half_secant_ohm_cm2']*1e-4)
        self.assertEqual(len(table('patents.csv')),254)
        self.assertEqual(len(table('stress.csv')),50)

    def test_independent_position_solver(self):
        for x,k in [(.1303,.06328),(.13*.97,.06328*.8),(.135*1.03,.0638*1.2),(.04,.05)]:
            for m in (1,2):
                actual=model.solve(x,k,m)
                solution=integrate(x,k,m,1.)
                for i in range(13):
                    self.assertAlmostEqual(solution(i/12)[2],actual.actual(i/12),10)
                if m==2:
                    inner,outer=actual.observations()
                    self.assertAlmostEqual(inner,model.VT*(solution(.75)[1]-solution(.25)[1]),11)
                    self.assertAlmostEqual(outer,model.VT*(solution(1)[1]-solution(0)[1]),11)

    def test_even_component_and_splits(self):
        for x in (.01,.1,.14):
            peak=sqrt(x)/tanh(sqrt(x))
            for m in (1,2):
                self.assertAlmostEqual(model.solve(x,0,m).local(1),peak,12)
        k=6328*guarantee.T//100000
        x=1303*guarantee.T//10000
        for j in (0,1,5,13,18,23,29):
            d=F(j,29)
            sol=integrate(x/guarantee.T,k/guarantee.T,2,float(d))
            e,f=sol(float((1+d)/2)),sol(float((1-d)/2))
            E=(e[2]+f[2])/2
            C=sol(float(d/2))[2]
            # Outward rounded envelope and Simpson inequality.
            self.assertGreater(E+2*C,3.)
            self.assertLessEqual(E-1,passive.upper(x,k,k,d,d,True)/guarantee.T+2e-11)
            self.assertLessEqual(C-1,passive.upper(x,k,k,d,d,False)/guarantee.T+2e-11)
            h=e[0]-f[0]
            v=(e[1]-f[1])/(2*k/guarantee.T)
            self.assertTrue(d-1.e-10<=h<=15*d/14+1.e-10)
            self.assertTrue(12*d/13-1.e-10<=v<=d+1.e-10)

    def test_new_bound(self):
        self.assertEqual(reach.certificate(),saved('reach'))
        self.assertEqual(guarantee.report(),saved('guarantee'))
        results=differential.report()
        self.assertEqual(results,saved('differential'))
        self.assertLess(results['acceptance']['uniform_stock_mAh_cm2'],.994)
        self.assertGreater(saved('passive')['required_mAh_cm2'],1.030)
        self.assertLess(saved('inverse')['profile_ppm'],1.1)
        for i in (0,1):
            limit=(6.2,.15)[i]
            total=sum((2*n/(2*n+1))*(abs(row[i])+2*abs(row[2+2*i])*(.041 if i else .02)
                      +abs(row[3])*(.02 if i else .041)) for n,row in enumerate(model.COEF,1))/1e6
            self.assertLess(total,limit)

    def test_differential_error(self):
        rng=random.Random(9007)
        for j in range(64):
            x=rng.uniform(.125,.135)
            r=rng.choice((.8,1.2))
            d=model.solve(x,rng.uniform(.0628,.0638))
            p=model.solve(x*rng.uniform(.97,1.03),r*rng.uniform(.0628,.0638))
            a,b=[rng.uniform(-.0005,.0005) for _ in range(2)]
            g=1+rng.uniform(-.001,.001)
            def indicator(profile):
                z=profile.primitive
                avg=((z(.75+b)-z(.25+a))+(z(.75-a)-z(.25-b)))/2
                m=.5-g*avg/z(1)+rng.uniform(-5e-6,5e-6)
                v=profile.observations()[1]*(1+rng.uniform(-.0005,.0005))
                return 5.4*m+.098*(v/model.VT)**2
            delta=indicator(d)-indicator(p)
            self.assertLess(delta*(r-1),0)
            self.assertLess(abs(delta-(model.indicator(d)-model.indicator(p))),71.e-6)

    def test_defect_and_assay(self):
        self.assertEqual(bench.report(),saved('bench'))
        self.assertEqual(assay.report(),saved('assay'))
        self.assertGreater(bench.offset()['passive_stock_floor_mAh_cm2'],1.29)
        self.assertLess(bench.offset()['fails_above_uV'],2.)
        self.assertLess(assay.report()['max_assumed_stock_used_mAh_cm2'],1.)
        self.assertGreater(bench.counterfeit()['final_edge_changed_mAh_cm2'],1.)
        for s in (-1,-.5,0,.5,1):
            self.assertAlmostEqual(bench.hidden(s)[0],0.,15)
        for s in (.08,.12,.25,.43):
            h=1.e-5
            d,j=bench.hidden(s)
            a,b=[bench.hidden(s+t)[0] for t in (-h,h)]
            self.assertAlmostEqual((a+b-2*d)/h**2,j*bench.K0*model.VT,11)
        n=8192
        for i in range(4):
            estimate=sum((1 if cos(4*pi*(j+.5)/n)>0 else -1)*((j+.5)/n)**(2*i)
                         for j in range(n))*2/n
            self.assertAlmostEqual(float(assay.moment(i)),estimate,7)

    def test_tables(self):
        for name in ('matched','grid','samples'):
            self.assertEqual((HERE/(name+'.csv')).read_text(),replay.encode(getattr(replay,name)()))
        savedrows=table('schedules.csv')
        for key,method,sign in [('constant_0.97','balanced',0),('constant_1.03','uncorrected',0),
                                ('constant_1.0','differential',-1.),('constant_0.97','outer',1.),
                                ('neg_bv_to_pos_bv','differential',0)]:
            row=dict(case=key,**replay.run(dict(replay.histories())[key],method,sign,.99999 if sign else 1.))
            self.assertIn(next(csv.DictReader(io.StringIO(replay.encode([row])))),savedrows)

    @unittest.skipUnless(os.getenv('FULL')=='1','Set FULL=1 for exact tensors and long replay')
    def test_full(self):
        self.assertEqual(inverse_proof.certificate(),saved('inverse'))
        self.assertEqual(passive.report(),saved('passive'))
        self.assertEqual((HERE/'schedules.csv').read_text(),replay.encode(replay.schedules()))


if __name__=='__main__':
    unittest.main()
