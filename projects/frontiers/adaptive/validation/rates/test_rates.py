"""Run offline with python3 -B test_rates.py. RATES_PDF enables image replay."""
import csv
from fractions import Fraction as Q
from itertools import product
import os
from pathlib import Path
import sys
import unittest
from xml.etree import ElementTree

import figure
import pulse
import rates as r

sys.path.insert(0, str(r.HERE.parent))
from inverse import Family, Incompatible, Reading


class TestRates(unittest.TestCase):
    def test_saved_results(self):
        for name, data in r.outputs().items():
            self.assertEqual(data, (r.HERE / name).read_text())
        drawing = figure.svg()
        self.assertEqual(drawing, (r.HERE / 'timing.svg').read_text())
        ElementTree.fromstring(drawing)

    def test_position_count_and_metadata(self):
        with (r.HERE / 'readings.csv').open() as f:
            data = list(csv.DictReader(f))
        self.assertEqual(len(data), 140)
        for panel, sequence in [('L4b', r.LAN), ('Y5b_gel', r.YANG),
                                ('Y5b_base', r.YANG), ('Y6c', ('',) * 5)]:
            markers = [q for q in data if q['panel'] == panel]
            self.assertEqual(len(markers), 5 * len(sequence))
            for i, row in enumerate(markers):
                self.assertEqual(int(row['cycle']), i + 1)
                self.assertEqual(float(row['rate_C'] or 0), sequence[i // 5] or 0)

    def test_rate_and_return(self):
        g = list(r.groups())
        l4 = [z for z in g if z['panel'] == 'L4b']
        self.assertLess(l4[5]['max_hi'], 126)
        self.assertGreater(l4[3]['min_lo'], 126)
        z = r.table()
        self.assertLess(z['L5e', '6h'].hi, 126)
        self.assertGreater(z['L5e', '24h_partial'].lo, 126)
        controls = list(r.block_tests(z))
        gel = [i for i in controls if i['panel'] == 'Y5b_gel']
        self.assertLess(gel[0]['min_gap_mAh_g'], 0)
        self.assertGreater(gel[1]['min_gap_mAh_g'], 13)
        self.assertGreater(gel[2]['min_gap_mAh_g'], 15)

    def test_uniform_gain_and_shift_errors(self):
        for ref in ('Z6a_80', 'Z5a_80'):
            bands = r.factorial(r.table(), ref)
            for a, b, c, d in product(*[(v.lo, v.value, v.hi) for v in bands]):
                out = r.effect(a, b, c, d)
                self.assertGreater(out['slow_pct'], 80)
                self.assertLess(out['fast_pct'], 63)
                self.assertLess(out['apparent_min_speed_pp_h'], 30)
                # Separate feasible sets just below the minimum error and touch
                # both intervals exactly at the optimum.
                e = out['gain_fit_min_error_mAh_g']
                self.assertAlmostEqual((a-e)/(b+e), (c+e)/(d-e))
                e -= 1e-6
                self.assertGreater((a-e)/(b+e), (c+e)/(d-e))
                e = out['shift_fit_min_error_mAh_g']
                self.assertAlmostEqual((b-a)+2*e, (d-c)-2*e)
                self.assertGreater(out['slow_demand_at_fast_stop_pct'], out['fast_pct'])

    def test_clock_interval_enclosures(self):
        rows = list(r.clocks(r.table()))
        for row in rows:
            ref = row['warm_reference']
            k = row['speed_cap_pp_h']
            k = r.inf if k == 'none' else k
            for p in product(*[(v.lo, v.value, v.hi) for v in r.factorial(r.table(), ref)]):
                z = r.effect(*p)
                th, stop = r.clock_floor(z['slow_pct'], z['fast_pct'], z['slow_rate_pp_h'],
                                         z['fast_rate_pp_h'], k)
                self.assertGreaterEqual(60*th+1e-9, row['stress_lower_min'])
                self.assertGreaterEqual(60*stop+1e-9, row['stop_stress_lower_min'])

    def test_clock_floors_against_general_solver(self):
        # Use exact rational numbers at the nominal image readings. Test both
        # sides of the time boundary and strictness at the boundary itself.
        tick = Q(1, 10**6)
        for ref in ('Z6a_80', 'Z5a_80'):
            a, b, c, d = [Q(str(x.value)).limit_denominator(10**6)
                          for x in r.factorial(r.table(), ref)]
            rs, rf = 7500 / b, 15000 / d
            u, v = 100*a/b, 100*c/d
            for k in (20, 25, 30, 40, 50, 75, 100, 1000000):
                def fits(hs, hf, error=0):
                    try:
                        Family((Reading(hs, rs, u-error, u+error),
                                Reading(hf, rf, v-error, v+error)), k)
                    except Incompatible:
                        return False
                    return True

                self.assertEqual(fits(0, 0), k >= (u-v) / (a/75 - c/150))
                delays = r.clock_floor(u, v, rs, rf, Q(k))
                for (hs, hf), delay in zip([(2-70/rs, 2-70/rf), (2-u/rs, 2-v/rf)], delays):
                    self.assertFalse(fits(hs, hf))
                    self.assertFalse(fits(hs+delay-tick, hf))
                    self.assertEqual(fits(hs+delay, hf), k < rs)
                    self.assertTrue(fits(hs+delay+tick, hf))
                self.assertFalse(fits(2-u/rs, 2-v/rf, (u-v)/2-tick))
                self.assertTrue(fits(2-u/rs, 2-v/rf, (u-v)/2))

    def test_disturbance_crossings(self):
        self.assertEqual(r.serialize(pulse.summary()), (r.HERE / 'pulse.csv').read_text())
        with (r.HERE / 'pulse_positions.csv').open() as f:
            rows = list(csv.DictReader(f))
        self.assertEqual([int(j['x_px']) for j in rows], list(range(932, 1201)))
        # Reject stray label pixels and any unexpected extra threshold crossing.
        y = [float(j['y_px']) for j in rows]
        self.assertLess(max(abs(a-b) for a, b in zip(y, y[1:])), 7)
        self.assertEqual(sum((a-240.22)*(b-240.22) < 0 for a, b in zip(y, y[1:])), 3)
        first, up, last, end = list(pulse.summary())[:4]
        for a, b in zip((first, up, last), (up, last, end)):
            self.assertLess(a['hi'], b['lo'])

    @unittest.skipUnless(os.getenv('RATES_SI'), 'Supply S15 for raw replay')
    def test_supplement(self):
        rows = pulse.trace(Path(os.environ['RATES_SI']))
        self.assertEqual(r.serialize(rows), (r.HERE / 'pulse_positions.csv').read_text())

    @unittest.skipUnless(os.getenv('RATES_PDF'), 'Supply PDFs for raw replay')
    def test_images(self):
        import extract
        rows = extract.observations(Path(os.environ['RATES_PDF']))
        self.assertEqual(r.serialize(rows), (r.HERE / 'readings.csv').read_text())


if __name__ == '__main__':
    unittest.main()
