"""Independent checks of A46–A53. No MAT files required."""
from itertools import product
import unittest

import numpy as np

from charge_prefix import envelope
from rate_extract import pair
from rate_thermal import conditions, critical, feasible, run as check_heat, weights
from rate_visits import event, run as check_visits
from voltage import table


def vertices(h,i,v,x,a):
    # Enumerate each possibility for the fractional interval and all vertices
    # of its box intersected by one equality. No assumptions on voltage order.
    answers = []
    for j in range(len(h)):
        boxes = [(0. if k==j else h[k]*(i[k]-a),h[k]*(i[k]+a)) for k in range(j+1)]
        for free in range(j+1):
            for point in product(*(b if k!=free else [0.] for k,b in enumerate(boxes))):
                p = list(point)
                p[free] = x-sum(p)
                l,u = boxes[free]
                if l-1e-10<=p[free]<=u+1e-10:
                    answers.append(sum(q*z for q,z in zip(p,v))/x)
    return min(answers),max(answers)


class Prefix(unittest.TestCase):
    def test_rebounds_and_partial_endpoint(self):
        h,i = [.1,.15,.17,.14],[2.,1.8,2.,2.1]
        for v in ([4.,2.,4.1,3.],[1.,1.,1.,1.],[2.,2.3,2.5,3.]):
            for x in (.08,.21,.32,.64):
                a,e = .7,.002
                lo,hi = vertices(h,i,v,x,a)
                lower,upper,_ = envelope(h,i,v,x,a,e)
                self.assertAlmostEqual(lower[0],lo-e,places=12)
                self.assertAlmostEqual(upper[0],hi+e,places=12)

    def test_support(self):
        self.assertIsNone(envelope([1],[1],[4],1))
        m,n,_ = envelope([1,1],[2,2],[4,2],2,0,0)
        self.assertAlmostEqual(m[0],4)
        self.assertAlmostEqual(n[0],4)
        for bad in ([0.],[float('nan')],[-1.]):
            with self.assertRaises(ValueError):
                envelope([1],bad,[3],.5)

    def test_tail_identity_in_both_directions(self):
        a,b = dict(record='A'),dict(record='B')
        def trace(t,v):
            return np.array([[t,t],[1.,1.],v,[25.,25.]])
        paths = {'A':trace(1,[3.8,3.]),'B':trace(.75,[3.6,2.9])}
        x,s,t = pair(a,b,paths)
        self.assertAlmostEqual(x,1.5)
        self.assertAlmostEqual(s+t,6.8-.75*6.5)
        self.assertAlmostEqual(t,1.5)
        self.assertTrue(np.allclose(pair(b,a,paths),(x,-s,-t)))


class Thermal(unittest.TestCase):
    def test_current_interpolation(self):
        box = [dict(nominal_A=a,max_delta_A=.01) for a in (1.5,3.,6.)]
        theta = weights(box)
        for shocks in product((-.034,.034),repeat=3):
            a,b,c = [x+y for x,y in zip((1.5,3.,6.),shocks)]
            self.assertLessEqual(theta[0],(b-a)/(c-a))
            self.assertLessEqual((b-a)/(c-a),theta[1])

    def test_synthetic_thermal_solution(self):
        for gamma in (-.015,.015):
            pp = []
            for i,temp in ((1.5,24.),(3.,27.),(6.,35.)):
                v = 3.8-.045*i+gamma*temp
                pp.append(dict(lo_V=v,hi_V=v,lo_C=temp,hi_C=temp))
            lines = list(conditions((1/3,1/3),pp,1 if gamma>0 else -1,0.))
            self.assertTrue(all(c+m*abs(gamma)>=0 for k,c,m in lines))
            self.assertFalse(all(c>=0 for k,c,m in lines))
            self.assertTrue(feasible(lines)['ok'])

    def test_temperature_envelope(self):
        # t >= max(2-y, y-1, 0), with y reciprocal coefficient magnitude
        w = critical([('a',2.,-4.),('b',-2.,2.),('c',-2.,3.)])
        self.assertEqual(w['min_C'],.5)
        self.assertAlmostEqual(w['gamma_mV_K'],1000/1.5)
        self.assertEqual(w['left'],'a')
        self.assertEqual(critical([('a',-1.,-2.)])['gamma_mV_K'],'limit')
        self.assertEqual(critical([('a',1.,-2.)])['gamma_mV_K'],0.)

    def test_threshold_witnesses(self):
        s = table('rates_threshold')
        heat = table('rates_thermal')
        for key in ('primary','first','compact'):
            by_cell = {r['cell']:r for r in s if r['cohort']==key and r['visit']=='all'}
            self.assertEqual(len(by_cell),6)
            for cell,r in by_cell.items():
                self.assertGreater(float(r['required_C']),0)
                cases = [a for a in heat if a['cohort']==key and a['cell']==cell and a['visit']=='all']
                self.assertEqual(len(cases),2)
                for a in cases:
                    self.assertEqual(float(r['required_C'])>float(a['error_C']),a['excluded']=='True')


class Cohort(unittest.TestCase):
    def test_replay(self):
        check_visits()
        check_heat()

    def test_confirmation_after_gap(self):
        batch = [(i,dict(one=dict(cycle=i,folder=i,start=str(i)))) for i in (0,1,2,4,5)]
        values = [1.,.8,.79,.76,.81]
        self.assertEqual(event(batch,values,False)['cross_cycle'],2)
        self.assertEqual(event(batch,values,True)['cross_cycle'],'')
        self.assertEqual(event(batch,values,True)['low_cycle'],2)

    def test_audit(self):
        a = table('rates_audit')
        self.assertEqual(len(a),1713)
        self.assertEqual(len({r['trace_sha256'] for r in a}),1712)
        self.assertEqual(sum('wall' in r['excluded'] for r in a),7)
        v = table('rates_visits')
        self.assertEqual(len(v),291)
        self.assertEqual(sum(not r['primary_skip'] for r in v),287)
        self.assertTrue(all(not r['half'].split('_dchg_')[1].startswith('(b') for r in v))

    def test_regression(self):
        s = [r for r in table('rates_summary') if r['cohort']=='primary' and r['cell']=='all']
        self.assertEqual([int(r['rejects']) for r in s],[166,159,133])
        self.assertEqual([int(r['final_robust']) for r in s],[6,6,6])
        self.assertEqual(sum(r['excluded']=='True' for r in table('rates_current')
                             if r['x_Ah']=='1.5' and r['cohort']=='primary'),112)
        self.assertTrue(all(float(r['Wh_pp'])>0 for r in table('rates_retention') if r['final']=='True'))


if __name__=='__main__':
    unittest.main()
