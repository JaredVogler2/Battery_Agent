"""Independent geometry, repeat selection, source and result checks for A60–65."""
import itertools
from math import isclose
import unittest

import numpy as np

from shift_window import extrema
from sodium_rate import changes, run
from sodium_rate_extract import integrate
from sodium_registration import bracket, lower
from voltage import table


def vertices(q,v,x,H,gain):
    """Solve in physical gain and shift, enumerating all boundary intersections."""
    lines = [(1,0,1-gain),(1,0,1+gain),(0,1,0),(0,1,H)]
    lines += [(p,-1,u) for p in q for u in (0.,x)]
    for (a,b,c),(d,e,f) in itertools.combinations(lines,2):
        det = a*e-b*d
        if not det:
            continue
        g,z = (c*e-b*f)/det,(a*f-c*d)/det
        if 1-gain-1e-10<=g<=1+gain+1e-10 and -1e-10<=z<=H+1e-10:
            yield np.diff(np.clip(g*q,z,z+x))@v/x


class RegistrationTests(unittest.TestCase):
    def test_all_vertices(self):
        rng = np.random.default_rng(87)
        for _ in range(18):
            q = np.r_[0,np.cumsum(rng.uniform(.05,.12,15))]
            v = rng.uniform(1.,4.,len(q)-1)
            w = np.r_[0.,np.cumsum(np.diff(q)*v)]
            for gain,H in ((0.,0.),(0.,.25),(.13,0.),(.13,.26)):
                x = .35
                solutions = list(vertices(q,v,x,H,gain))
                low,high = extrema(q,w,x,H,gain,.002)
                for (u,g,p),expected,e in ((low,min(solutions),-.002),(high,max(solutions),.002)):
                    self.assertAlmostEqual(u,expected+e)
                    self.assertAlmostEqual((np.diff(np.clip(g*q,p,p+x))@v)/x+e,u)
                    self.assertTrue(0-1e-10<=p<=H+1e-10 and abs(g-1)<=gain+1e-10)

    def test_support_and_validation(self):
        q,w = [0,1],[0,3]
        self.assertIsNone(extrema(q,w,.95,.05))
        self.assertTrue(isclose(extrema(q,w,.95,.05,0)[0][0],2.998))
        for x,H in ((.5,-.1),(-.01,0),(.5,float('nan'))):
            with self.assertRaises(ValueError):
                extrema(q,w,x,H)
        with self.assertRaises(ValueError):
            extrema([0,1,1],[0,3,4],.5,.1)

    def test_corner_check(self):
        from check_registration import inspect, corner
        q = np.arange(101)/100
        v = np.linspace(4.,2.,100)
        w = np.r_[0.,np.cumsum(np.diff(q)*v)]
        self.assertGreater(min(inspect(q,v)),0.)
        for g,H in ((.01,.02),(0,.025)):
            for side,hit in enumerate(extrema(q,w,.5,H,g)):
                self.assertAlmostEqual(corner((q,v),bool(side),H*1000,g),hit[0])
        with self.assertRaises(ValueError):
            inspect(q,v[::-1])

    def test_reverse_charge(self):
        t = np.array([0.,5.,10.])/3600
        i = np.array([-.001,.0625,.0625])
        v = np.array([2.,3.,3.8])
        dq = i*np.diff(t,prepend=0)
        data = np.array([t,t,v,i,np.cumsum(dq),np.cumsum(dq*v),[25]*3,[1,2,3],[0,1,1]])
        row,(q,w) = integrate(data,'charge')
        self.assertEqual(row['reason'],'')
        self.assertAlmostEqual(w[1]/q[1],3.8)
        self.assertAlmostEqual(w[-1]/q[-1],3.4)
        data[4,-1] = data[4,1]/2
        row,curve = integrate(data,'charge')
        self.assertGreater(row['back_mAh'],0)
        self.assertIsNone(curve)

    def test_shared_errors(self):
        def set_of(s,m,f,c):
            return {key:dict(nominal_V=x,lo_V=x-.002,hi_V=x+.002)
                    for key,x in zip(('slow','second','first','charge'),(s,m,f,c))}
        out = changes(set_of(3,2.9,2.8,3.1),set_of(3.1,2.7,2.9,3.3))
        self.assertAlmostEqual(out['G_mV'],300)
        self.assertAlmostEqual(out['K_mV'],400)
        self.assertAlmostEqual(out['either_lo'],-8.0004,5)
        self.assertGreater(out['K_lo'],out['Hs_lo']+out['G_lo'])
        self.assertAlmostEqual(lower([3.002,3.098,2.798,2.902,2.898,2.702],'either'),-8)

    def test_bracket(self):
        result = bracket(lambda x:1.2-x,2.)
        self.assertLess(result['lo_mAh'],1.2)
        self.assertGreater(result['hi_mAh'],1.2)
        self.assertEqual(bracket(lambda x:3-x,2.)['status'],'support exhausted')
        means = {(r['cohort'],r['metric']):float(r['mean_lo']) for r in table('sodium_rate_summary')
                 if r['offset_mAh']=='0' and r['width_Ah']=='0.5'}
        for r in table('sodium_rate_registration'):
            if r['repeat']=='second' and r['gain']=='0.01':
                expected = means[r['cohort'],r['metric']]+.0004
                self.assertAlmostEqual(expected,float(r['initial_mV']),5)
            self.assertGreater(float(r['at_lo_mV']),0.)
            if r['hi_mAh']:
                self.assertLess(float(r['at_hi_mV']),0.)
                self.assertTrue(0<float(r['hi_mAh'])-float(r['lo_mAh'])<.00011)

    def test_cohorts_and_influence(self):
        run()
        results = table('sodium_rate_final')
        primary = [r for r in results if r['cohort']=='primary' and r['offset_mAh']=='0'
                   and r['width_Ah']=='0.5']
        self.assertEqual(len(primary),33)
        self.assertEqual(sum(float(r['G_lo'])>0 for r in primary),14)
        self.assertEqual([r['cell'] for r in primary if float(r['G_hi'])<0],['MJBRe021'])
        for k in ('counter','unique_ids'):
            other = {r['cell']:r for r in results if r['cohort']==k and r['offset_mAh']=='0'
                     and r['width_Ah']=='0.5'}
            self.assertEqual([r['cell'] for r in primary if r['record']!=other[r['cell']]['record']],
                             ['MJBRe021'])
            self.assertTrue(all(float(r['G_hi'])>0 for r in other.values()))

    def test_window_witnesses(self):
        for key,g in itertools.groupby(table('sodium_rate_windows'),
                                      key=lambda r:(r['record'],r['role'],r['width_Ah'])):
            lo,hi,missing = float('inf'),-float('inf'),False
            for r in g:
                if not r['lo_V']:
                    missing = True
                    continue
                self.assertFalse(missing)
                self.assertLessEqual(float(r['lo_V']),lo+1e-8)
                self.assertGreaterEqual(float(r['hi_V']),hi-1e-8)
                lo,hi = float(r['lo_V']),float(r['hi_V'])
                for side in ('lo','hi'):
                    self.assertTrue(.99<=float(r[side+'_gain'])<=1.01)
                    self.assertTrue(0<=float(r[side+'_skip_Ah'])<=float(r['offset_mAh'])/1000)


if __name__=='__main__':
    unittest.main()
