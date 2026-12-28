"""C95–100. Exact witnesses, numerical controls and optional archive replay."""
import csv
import os
import sys
import unittest
from math import log1p
from pathlib import Path

import numpy as np
from scipy.optimize import linprog

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import rest_certificate as cert
import rest_four
import rest_design as design
import rest_diffusion as pulse
import rest_forecast as forecast


class RestBounds(unittest.TestCase):
    def test_four_versus_three(self):
        lo,hi = rest_four.prove()
        self.assertGreater(lo,cert.Q('5.9695947178'))
        self.assertLess(hi,cert.Q('5.9695947179'))

    def test_outside_three_reading_window(self):
        with self.assertRaises(ValueError):
            cert.certify(cert.Q('2.07'))
        with self.assertRaises(ValueError):
            cert.exp_bounds(cert.Q(97))

    def test_certificates(self):
        for f in (cert.certify_pair,cert.certify):
            lo,hi = f()
            self.assertLessEqual(lo,hi)
            self.assertLess(hi-lo,cert.Q('1e-10'))

    def test_fixed_against_grid_lp(self):
        k = np.linspace(0,8,16001)
        f = np.exp(-4*k)-np.exp(-5*k)
        g = np.exp(-3*k)-np.exp(-4*k)
        A = design.balanced(4,1,1)[4]
        cutoff = design.decay(4,1,1,log1p(.25))[1]
        for q in (0,A,(A+cutoff)/2,cutoff,2*cutoff):
            c,risk = design.fixed(4,1,1,q)
            res = linprog([q,1],np.vstack([np.c_[-g,-np.ones_like(k)],np.c_[g,-np.ones_like(k)]]),
                          np.r_[-f,f],bounds=(0,None))
            self.assertTrue(res.success)
            self.assertAlmostEqual(res.fun,risk,places=6)
            self.assertLessEqual(abs(f-c*g).max()+q*c,risk+1e-10)
        self.assertEqual(design.fixed(4,1,1,cutoff)[0],0)

    def test_envelope_and_cutoff(self):
        q = .001
        s,c,risk,H = design.design(4,1,q)
        self.assertAlmostEqual(.5+1000*risk,11.3306114667,8)
        self.assertAlmostEqual(H,.6628774282,8)
        _,_,a,b,A,B,_ = design.balanced(4,1,s)
        p = (q+B)/(A+B)
        def h(z):
            return p*design.decay(4,1,z,a)[1]-(1-p)*design.decay(4,1,z,b)[1]
        self.assertAlmostEqual(h(s),q,12)
        self.assertAlmostEqual(h(H),0,12)
        self.assertGreater(h(H-.001),0)
        self.assertLess(h(H+.001),0)
        for z in np.linspace(.02,3.98,50):
            self.assertLess(h(z),q)
            self.assertGreater(design.fixed(4,1,z,q)[1],risk)

    def test_time_scaling(self):
        a = design.design(4,1,.001)
        np.testing.assert_allclose(design.design(8,2,.001),np.array(a)*[2,1,1,2],rtol=1e-9)

    def test_design_table(self):
        rows = list(forecast.design_table())
        self.assertEqual(len(rows),60)
        forecast.verify({'design':rows})


class RestRecords(unittest.TestCase):
    def setUp(self):
        t = np.arange(0,14100,100)
        self.row = dict(t=t,i=t*0,v=3000-10*np.exp(-t/3000),source='test',file='one',
                        cell='a',T=10,load='regular',offset=0,duration=10000)

    def test_no_target_as_input(self):
        x,y,delta = forecast.primary(self.row)
        pred = next(pulse.score([self.row]))
        self.row['v'][41:] += 2
        xx,yy,dd = forecast.primary(self.row)
        np.testing.assert_array_equal(x,xx)
        self.assertEqual(y,yy)
        self.assertAlmostEqual(dd-delta,2)
        self.assertAlmostEqual(next(pulse.score([self.row]))['duration'],pred['duration']-2)

    def test_eligibility(self):
        self.row['i'][51] = 1
        self.assertEqual(forecast.select(self.row,4000,1000),(40,50,0))
        self.row['i'][50] = 1
        self.assertIsNone(forecast.primary(self.row))
        self.row['t'][30] = 2900
        self.assertEqual(forecast.select(self.row,4000,1000),'clock')
        self.row['t'] = self.row['t'][:46]
        self.assertEqual(forecast.select(self.row,4000,1000),'time')

    def test_weighted_fit(self):
        def example(cell,file,y):
            return dict(cell=cell,file=file,y=y,x=np.array([1,0]))
        data = [example('a','1',9)]*100+[example('a','2',1),example('b','3',2)]
        loss,j,c = forecast.fit(data)
        self.assertEqual((j,c),(0,2))
        self.assertAlmostEqual(loss,2)
        self.assertEqual(forecast.fit([example('c','4',-1)])[2],0)

    def test_finite_pulse(self):
        self.assertAlmostEqual(pulse.ratio(4,1,.9,10),.89482449565,9)
        for D in (.25,10,500):
            t = self.row['t']/1000
            self.row['duration'] = 1000*D
            self.row['v'] = 3500+20*(np.sqrt(t+D)-np.sqrt(t))
            for row in pulse.score([self.row]):
                self.assertAlmostEqual(row['duration'],0,9)
        with self.assertRaises(ValueError):
            pulse.ratio(1,1,1,10)

    def test_empty_target(self):
        out = pulse.measures([dict(status='time')])
        self.assertEqual((out['n'],out['duration'],out['bias_ten']),(0,'',''))

    def test_coverage(self):
        def read(name):
            with (forecast.OUT/('rest_forecast_'+name+'.csv')).open() as f:
                return list(csv.DictReader(f))
        rows = read('diffusion_commercial')
        self.assertEqual(sum(int(r['n']) for r in rows if r['ahead']=='1000'),939)
        self.assertTrue(all(r['duration']=='' for r in rows if r['rest']=='8000'))
        primary = read('transfer')
        self.assertEqual(sum(int(r['n']) for r in primary if r['source']=='A123'),4324)
        self.assertTrue(all(r['lag']=='900' for r in primary))
        self.assertEqual(len(read('diffusion_cells')),68)

    @unittest.skipUnless(all(os.getenv(k) for k in ('A123_ROOT','MONIKES_ROOT','REHM_GEIS')),
                         'supply the three source directories for raw replay')
    def test_archives(self):
        a,m,r = [Path(os.environ[k]) for k in ('A123_ROOT','MONIKES_ROOT','REHM_GEIS')]
        self.assertEqual(len(forecast.replay(a,m)),7)
        self.assertEqual(len(pulse.replay(a,m,r)),4)


if __name__=='__main__':
    unittest.main()
