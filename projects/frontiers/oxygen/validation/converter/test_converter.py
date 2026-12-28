"""Analytic tests always run. Set F19_CONVERTER_SOURCE and F19X_SOURCE for the PDF and cell checks."""
import csv
import os
from pathlib import Path
import random
import tempfile
import unittest

import boards
import plot_limits
import converter as c

PDF = os.environ.get('F19_CONVERTER_SOURCE')
CELLS = os.environ.get('F19X_SOURCE')


def table(name):
    with (c.HERE/(name+'.csv')).open() as f:
        return list(csv.DictReader(f))


class Physics(unittest.TestCase):
    def test_exact_clip_and_ideal_buffer(self):
        # 1 A, two hours from 3 to 2 V, 16S. Cross 40 W at 1 h.
        trace = [(0,3),(2,2)]
        self.assertEqual(c.integrate_power(trace,1,40),(76.,4.,4.,0.,2.))
        self.assertEqual(c.integrate_power(trace,1,36),(71.,9.,9.,8.,2.))
        self.assertEqual(c.integrate_power(list(zip((0,2),(2,3))),1,40),(76.,4.,4.,4.,2.))
        self.assertAlmostEqual(c.required_rating(trace,1,.95,80,3),40.)
        self.assertEqual(c.integrate_power(trace,1,20,eta=.5),(38.,2.,2.,0.,2.))

    def test_reentry_and_constant_power(self):
        trace = [(0,4),(1,2),(1,2),(2,4),(3,3),(4,3)]
        h = c.reference(trace,1)
        self.assertEqual(h["crossings"],2)
        self.assertEqual(h["direct_prefix_Wh"], .98*28)
        self.assertEqual(h["tail_Wh"],40)
        self.assertEqual(c.integrate_power(trace,1,100)[0],40)
        self.assertAlmostEqual(c.required_rating([(0,2),(1,2)],1,.95,32,3),30.4)
        with self.assertRaises(ValueError):
            c.integrate_power(trace,1,-1)
        with self.assertRaises(ValueError):
            c.integrate_power(trace[::-1],1,120)

    def test_inverse_compared_with_split_segment_integration(self):
        rng = random.Random(814)
        trace = [(i/60,rng.uniform(2,4.3)) for i in range(500)]
        for amps in (.7, 11.7, 13.497):
            t = c.reference(trace,amps)['tail_Wh']
            for target in (.5,.95,.98):
                rating = c.required_rating(trace,amps,target,t,3.)
                self.assertAlmostEqual(c.integrate_power(trace,amps,rating)[0],t*target,8)
                self.assertLess(c.integrate_power(trace,amps,rating-.01)[0],t*target)

    def test_mean_certificate_and_sharpness(self):
        rng = random.Random(5401)
        for amps in (11.7,13.497):
            for watts in (400.,480.,570.):
                m = min(.9,watts/(48*amps))
                for _ in range(100):
                    a = [rng.uniform(2,4.3) for _ in range(60)]
                    y = sum(v if v >= 3 else min(.9*v,watts/(16*amps)) for v in a)
                    self.assertGreaterEqual(y/sum(a)+1e-12,c.mean_bound(sum(a)/len(a),m))
                # Mixture approaching 3 V from below and 4.3 V realizes the infimum.
                mu = 3.65
                low = 3.-1e-9
                w = (mu-low)/(4.3-low)
                observed = ((1-w)*min(.9*low,watts/(16*amps))+w*4.3)/mu
                self.assertAlmostEqual(c.mean_bound(mu,m),observed,8)
        for row in table('cumulative'):
            if row['status']=='need_mean':
                actual = c.mean_bound(float(row['needed_mean_V']),float(row['route_floor']))
                self.assertAlmostEqual(actual,float(row['required_retention']),5)
        self.assertEqual(c.certificate(2.,480.,11.7,0.,0.)['status'],'energy_only')
        self.assertEqual(c.certificate(1.,480.,11.7,0.,0.)['status'],'insufficient_even_ideal_path')

    def test_inverse_on_synthetic_efficiency_surface(self):
        # Construct an analytic efficiency map with a known inverse, including voltage dependence.
        lm = boards.LM.__new__(boards.LM)
        lm.eta = [[.87 + k*.02 + j/1000 for j in range(2,60)] for k in (0,1)]
        for v in (8.,10.,12.):
            amps, eta = lm.solve(v,11.7)
            expected = v*11.7*(.87+(v-8)*.005)/(12-.005*v*11.7)
            self.assertAlmostEqual(amps,expected)
            self.assertAlmostEqual(eta,expected*12/(v*11.7))
        for v, current in [(7.99,5),(12.1,5),(12,.01),(12,20)]:
            with self.assertRaises(ValueError):
                lm.solve(v,current)
        with self.assertRaises(ValueError):
            boards.interpolate([(0.,2.), (1.,4.)],1.1)

    def test_unknowns_bracketed(self):
        lm = boards.LM.__new__(boards.LM)
        lm.eta = [[.9]*58]*2
        # Part of the trace is below the board voltage range.
        trace = [(0,3.5),(1,1.5)]
        r = c.scaled({},trace,11.7,lm)
        self.assertAlmostEqual(r['unmapped_Wh'],7.)
        self.assertAlmostEqual(r['covered_eff_pct'],90.)
        self.assertAlmostEqual(r['conventional_max_Wh']-r['conventional_min_Wh'],.98*7)

    def test_pdf_hash_rejection(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d)/next(iter(boards.REPORTS))).write_bytes(b'unrecognized revision')
            with self.assertRaises(ValueError):
                boards.reports(d)


class SavedEvidence(unittest.TestCase):
    def test_derived_figure(self):
        from xml.etree.ElementTree import fromstring
        data = plot_limits.plot()
        fromstring(data)
        self.assertEqual(data,(c.HERE/'limits.svg').read_text())

    def test_energy_and_rating_limits(self):
        rows = table('rating')
        for r in rows:
            self.assertAlmostEqual(float(r['cap_out_Wh'])+float(r['lost_min_Wh']),float(r['tail_Wh']),5)
            self.assertLessEqual(float(r['ceiling_pct']),float(r['storage_ceiling_pct'])+1e-5)
            self.assertLessEqual(float(r['end_buffer95_Wh']),float(r['ideal_peak_buffer95_Wh']))
            if r['study']=='Song40':
                self.assertLess(float(r['ceiling_pct']),95.)
                if r['source_A']=='11.700000' and r['floor_V']=='48.000000':
                    self.assertGreater(float(r['ideal_min_W95']),501.)
            else:
                self.assertEqual(float(r['ceiling_pct']),100.)
        self.assertEqual(len(rows),36)
        for r in table('paired'):
            self.assertLess(float(r['conditional_mean_bound_Wh']),float(r['conditional_90_Wh']))
            self.assertLess(float(r['conditional_90_Wh']),float(r['capped_ceiling_Wh']))

    def test_comparisons_against_earlier_meter(self):
        with (c.HERE.parent/'instrument'/'overhead.csv').open() as f:
            early = list(csv.DictReader(f))
        self.assertEqual(len(early),6)
        for ref, prev in zip(table('reference'),early):
            self.assertEqual((ref['cycle'],ref['protocol']),(prev['cycle'],prev['protocol']))
            # Previous boost parity used a conservative upper bound on series losses.
            delta = float(ref['parity_eff_pct'])-float(prev['boost_parity_pct'])
            self.assertTrue(0 <= delta <= .025)

    def test_device_specific_failures(self):
        for r in table('inverting'):
            self.assertLess(float(r['max_out_V']),48.)
            self.assertGreater(float(r['min_out_V']),47.)
            self.assertGreater(float(r['below36_Wh']),0.)
            self.assertLess(float(r['no_overshoot_min_pct']),float(r['loss_interp_pct']))
            self.assertLess(float(r['loss_interp_pct']),float(r['no_overshoot_max_pct']))
            if r['study']=='Zheng14':
                self.assertLess(float(r['eta_interp_pct']),float(r['no_overshoot_min_pct']))
        rows = table('scaled')
        for r in rows:
            self.assertGreaterEqual(float(r['module_min_Aout']),.4)
            self.assertLessEqual(float(r['module_max_Aout']),11.8)
            self.assertLessEqual(float(r['tail_eff_hi_pct']),100.000001)
        song = {r['scenario']:float(r['series_minus_conv_min_Wh']) for r in rows if r['cycle']=='400'}
        self.assertGreater(song['base'],.6)
        self.assertLess(song['sweep_shape'],0.)
        self.assertLess(song['plus1pp'],0.)
        self.assertGreater(song['minus1pp'],0.)


@unittest.skipUnless(PDF, 'set F19_CONVERTER_SOURCE to the PDF directory')
class Reports(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lm,cls.pmp,cls.dc = boards.load(PDF)

    def test_physical_grid(self):
        b = self.lm
        for i in range(81):
            v = 8+i/20
            for current in (.7,11.7,13.497):
                lo,hi = c.lm_limits(b,current,0.,False,12.)
                if v < lo or v > hi:
                    with self.assertRaises(ValueError):
                        b.solve(v,current)
                    continue
                amps,eta = b.solve(v,current)
                # Independent inversion by interpolation at the solved current.
                row = [boards.interpolate([(j/5,a) for j,a in enumerate(curve,2)],amps) for curve in b.eta]
                physical = row[0]+(v-8)*(row[1]-row[0])/4
                self.assertAlmostEqual(eta,physical,12)
        self.assertAlmostEqual(self.dc.balance(11.7)[0],41.35725,4)
        self.assertEqual(self.dc.balance(.7),[])
        self.assertAlmostEqual(self.pmp.sample(36.,11.168),402.04-380.99)
        with self.assertRaises(ValueError):
            self.pmp.sample(35.,11.7)
        with self.assertRaises(ValueError):
            self.pmp.sample(36.,.1)

    def test_quadrature_against_dense_midpoints(self):
        # Compare two quadratures on a finely sampled ramp.
        for current in (.7,11.7):
            points = [(i/1000,3-i/1000) for i in range(1001)]
            a = c.scaled({},points,current,self.lm)
            b = c.scaled({},points,current,self.lm,nodes=((0.,1.),))
            self.assertLess(abs(a['covered_eff_pct']-b['covered_eff_pct']),1e-5)

    def test_reproduce_report_audit(self):
        self.assertEqual(c.serialize(list(c.checks(self.lm,self.pmp,self.dc))),
                         (c.HERE/'audit.csv').read_text())


@unittest.skipUnless(PDF and CELLS, 'set both F19_CONVERTER_SOURCE and F19X_SOURCE')
class WholeReplay(unittest.TestCase):
    def test_every_table(self):
        c.verify(c.results(Path(CELLS),Path(PDF)))
        lm,_,_ = boards.load(PDF)
        # Independent higher-density midpoint check on all six original profiles.
        dense = tuple(((2*i+1)/12-1,1/12) for i in range(12))
        for _, _, m, unit, _, d, _ in c.source.profiles(Path(CELLS)):
            if unit!='Wh' or m=='4330':
                continue
            amps=11.7 if m=='4320' else .7
            a=c.scaled({},d,amps,lm)
            b=c.scaled({},d,amps,lm,nodes=dense)
            self.assertLess(abs(a['conventional_min_Wh']-b['conventional_min_Wh']),.0001)


if __name__ == '__main__':
    unittest.main()
