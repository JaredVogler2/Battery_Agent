"""Offline replay, synthetic falsifiers and optional raw checks in fresh processes."""
import csv
import math
import os
from pathlib import Path
import random
import subprocess
import sys
import unittest

import bounds
import calibration
import change
import comparison
import figure
import rates
import readout
import span
import voltage
from comparison import HERE, Signal


def rows(name):
    with (HERE/(name+'.csv')).open() as f:
        return list(csv.DictReader(f))


class Mathematics(unittest.TestCase):
    def test_signed_balance(self):
        # Same depletion at two different known load interventions.
        g = 13.
        a = Signal(1200-g*8, 8., 2.)
        b = Signal(1200-(g+40)*4, 4., 1.)
        self.assertAlmostEqual(comparison.probe(a, b, 40), g)
        self.assertIsNone(comparison.probe(a, a, 40))
        self.assertTrue(bounds.allowed(a, b, 41, g, 0., 1.))
        self.assertFalse(bounds.allowed(a, b, 41, g, 3.99))
        self.assertAlmostEqual(comparison.known_off(Signal(1200,9,2), a), g)

    def test_ratio_contacts(self):
        k = 720/3.7
        t = bounds.ratio_tolerance(k, 0, 10, 10)
        self.assertAlmostEqual((1+10/k)*(1-t), (1+10/(k+10))*(1+t))
        self.assertAlmostEqual(bounds.contact(10, t, k), 10.)
        self.assertTrue(math.isinf(bounds.contact(10, .03, k)))
        self.assertLess(bounds.ratio_tolerance(k, 0, 10, 10, .05), 0.)
        self.assertAlmostEqual(comparison.clock_only(1+10/(k+7), 1, 10, 720), 7.)

    def test_all_rates_extremes_and_contact_witness(self):
        rng = random.Random(6642)
        for _ in range(100):
            ks = [rng.uniform(20, 800) for _ in range(9)]
            lo, hi = rng.uniform(0, 5), rng.uniform(10, 40)
            rho, scale, j = span.common_record(ks, lo, hi)
            self.assertAlmostEqual(rho, span.separation([min(ks), max(ks)], lo, hi))
            for b, q in ((lo, 1.), (hi, scale)):
                effective = [(k+b)*x/q for k, x in zip(ks, j)]
                self.assertLessEqual(max(abs(v-1) for v in effective), rho+1.e-12)
                self.assertAlmostEqual(span.fit_budget(effective), rho)
            # Smaller radii make lower and upper limits on the competing scale cross.
            u = (1+rho*.999)/(1-rho*.999)
            f = [(k+hi)/(k+lo) for k in ks]
            self.assertGreater(max(f)/u, min(f)*u)

    def test_linear_rate_and_curvature(self):
        i, j = (.1,.3,.5), (40.,12.,6.)
        d = [1100-120*a-7*x for a, x in zip(i,j)]
        self.assertAlmostEqual(rates.estimate(i, d, j), 7.)
        self.assertNotAlmostEqual(rates.estimate(i[:2], d[:2], j[:2]), 7.)
        self.assertGreater(rates.estimate(i,[1100,1090,900],j),0.)
        self.assertIsNone(rates.estimate(i[:2],[1.,2.],[1.,1.]))


class Readout(unittest.TestCase):
    def test_voltage_prefix(self):
        t = list(range(700))
        v = [3.62]*700
        for start, baseline in [(50,3.6),(410,3.4)]:
            v[start:start+32] = [baseline-.15]*32
            v[start+32:start+135] = [baseline]*103
            v[start+135:start+170] = [baseline-.03]*35
        y = voltage.marker(t, v)
        self.assertAlmostEqual(y.hour*3600, (184+544)/2)
        self.assertEqual(y.ready, 561)
        self.assertEqual(y, voltage.marker([z+600 for z in t[:562]], v[:562]))
        self.assertIsNone(voltage.marker(t[:561], v[:561]))
        with self.assertRaises(ValueError):
            voltage.marker([0,2,1], [3.,3.,3.])
        with self.assertRaises(ValueError):
            voltage.readout(1, 0, 720)

    def test_interval_and_file_comparison(self):
        from tempfile import TemporaryDirectory
        self.assertIsNone(voltage.interval(1, 2, 720, .1))
        self.assertEqual(voltage.interval(1, 1, 720, 0), (0.,0.))
        a, b = voltage.interval(1.1, 1, 720, .1)
        self.assertAlmostEqual(a, 0.)
        self.assertAlmostEqual(b, 720/3.7*(1.1/.9-1))
        with TemporaryDirectory() as d:
            f = Path(d)/'anonymous.csv'
            f.write_text('seconds,volts\n0,4.1\n1,4.0\n')
            self.assertEqual(voltage.compare_csv(f,f,720,.1)['status'],'missing marker')
            f.write_text('seconds,volts\n0,3.7\n1,3.5\n31,3.6\n135,3.58\n'
                         '350,3.2\n380,3.4\n480,3.4\n485,3.3\n505,3.3\n')
            self.assertEqual(voltage.compare_csv(f,f,720,.1)['status'],'conditional')

    def test_blind_to_persistence(self):
        t = [3.]*5 + [2.5]*6
        values = list(change.compare(t, 720))
        self.assertGreater(values[0][1]['upper5'], 10)
        self.assertEqual(values[4][1]['upper5'], 0.)
        self.assertGreater(values[5][1]['first'], 10)

    def test_markers(self):
        data = rows('markers')
        self.assertEqual(len(data), 532)
        self.assertEqual(sum(float(r['hour']) == float(r['anchor']) for r in data), 509)
        anchors = comparison.dynamic()['3']
        for r in data:
            self.assertLessEqual(float(r['hour'])*3600, float(r['ready']))
            self.assertLessEqual(float(r['ready']), float(r['h'])*3600+.001)
            cell, n = int(r['cell']), int(r['cycle'])
            if cell < 53:
                s = anchors[cell, n]
                self.assertEqual(s, Signal(float(r['D']),float(r['J']),float(r['hour'])))
        expected = [r['H3'] for r in comparison.read('challenge/life.csv') if r['cell']=='66']
        self.assertEqual(expected, [r['hour'] for r in rows('pilot')])


class Replay(unittest.TestCase):
    def test_tables(self):
        for module in (comparison, rates, readout, bounds, span, change, calibration):
            for name, data in module.report().items():
                with self.subTest(name=name):
                    self.assertEqual((HERE/(name+'.csv')).read_text(), data)
        self.assertEqual(figure.render(), (HERE/'comparison.svg').read_text())

    def test_headlines(self):
        self.assertEqual(len(rows('claims')),21)
        self.assertTrue(all(float(r['gain'])>0 for r in rows('gains') if r['group']=='811'))
        primary = [r for r in rows('pairs') if r['series']=='3' and int(float(r['d']))==50]
        self.assertEqual(len(primary),30)
        self.assertAlmostEqual(sum(abs(float(r['pair'])-float(r['truth']))
                                   for r in primary)/len(primary),15.6691807,places=5)
        high = [r for r in rows('rate_tests') if r['channels']=='456']
        self.assertEqual((len(high), sum(float(r['estimate']) >=10 for r in high)),(57,44))
        for method, expected in [('first',2403),('last',2),('median5',2),('upper5',3)]:
            fixed = [r for r in rows('fixed') if r['signal']=='H3' and r['method']==method]
            self.assertEqual(sum(int(r['used']) for r in fixed),4968)
            self.assertEqual(sum(int(r['flagged']) for r in fixed), expected)

    def test_raw_if_requested(self):
        for key, script in [('CUI_SOURCE','voltage_source'), ('CALCE_CS2','rate_source'),
                            ('FIRST_CLAIMS','patents'), ('CUI_CHALLENGE_LIFE','pilot')]:
            if key in os.environ:
                source = Path(os.environ[key]).resolve()
                if key == 'CUI_CHALLENGE_LIFE':
                    source /= '811_DST_400ohm.csv'
                subprocess.run([sys.executable, '-B', str(HERE/(script+'.py')), str(source)],
                               check=True)


if __name__ == '__main__':
    unittest.main()
