from itertools import combinations, product
import os
from pathlib import Path
import sys
import tempfile
import unittest

import pulse
import figure
import physical as p
from physical import R, FAST, SLOW, Trial

sys.path.insert(0, str(p.HERE.parent))
import inverse
import retime
from surface import Surface


class TestPhysical(unittest.TestCase):
    def setUp(self):
        self.z = p.zhang()

    @unittest.skipUnless(os.environ.get('F20_PHYSICAL_SOURCE'), 'supply three PDFs for marker audit')
    def test_source_markers(self):
        import extract
        for fn in (extract.zhang, extract.maurer, extract.knap):
            self.assertEqual(fn(os.environ['F20_PHYSICAL_SOURCE']),
                             (p.HERE / (fn.__name__ + '.csv')).read_text())

    def test_data_and_time_origin(self):
        self.assertEqual([x.h*60 for x in self.z], [10, 20, 30, 60, 120, 300])
        self.assertEqual([x.rate for x in self.z], [FAST]*5+[SLOW])
        self.assertEqual(self.z[-1].q, R('.858788'))
        self.assertAlmostEqual(float(self.z[-1].stop*60), 375.7754, places=4)
        self.assertAlmostEqual(float(self.z[-1].virtual()[0]*60), 360.62033, places=5)
        self.assertLess(abs(p.zhang(by_difference=False)[-1].q - self.z[-1].q), R('.003'))
        self.assertEqual(len(p.zhang('simulation')), 7)
        self.assertTrue(all(x.h != 4 for x in self.z))
        with self.assertRaises(ValueError):
            self.z[0].virtual(SLOW)

    def test_prefixes_and_rate_surface(self):
        for case, trials, fast, slow in p.witnesses(self.z):
            for v in trials:
                self.assertTrue(p.first_stop(fast if v.rate == FAST else slow, v))
                if fast == slow:
                    self.assertTrue(p.first_stop(fast, Trial(v.virtual()[0], FAST, v.q)))
            self.assertGreaterEqual(min(p.slopes(fast)), 0)
            concave = p.slopes(fast) == sorted(p.slopes(fast), reverse=True)
            self.assertEqual(concave, case != 'common_reacceleration')
            if fast != slow:
                d = p.diagnosis(self.z)['gap_floor_Ah']
                self.assertTrue(all(b-a == d for (_, a), (_, b) in zip(fast, slow)))
                for branch, group in [(fast, trials[:-1]), (slow, trials[-1:])]:
                    h, q = branch[1]
                    k = p.slopes(branch)[1]
                    back = [(R(0), q-k*h)] + branch[1:]
                    self.assertGreater(back[0][1], 0)
                    self.assertLess(max(p.slopes(back)), SLOW)
                    self.assertTrue(all(p.first_stop(back, t) for t in group))
        # Equality with demand before a reported stop invalidates the trial.
        self.assertFalse(p.first_stop([(0, R(0)), (1, R(1))], Trial(R(0), R(1), R(1))))

    def test_existing_inverse_and_surface(self):
        # Parent models permit a positive initial inventory. Slope below 0.68
        # is feasible when the origin is free. No supplied zero-time marker.
        data = [inverse.Reading(x.h, x.rate, x.q, x.q) for x in self.z]
        speed = max(p.slopes([(x.stop, x.q) for x in self.z]))
        self.assertLess(speed, SLOW)
        inverse.Family(data, speed, 1)
        with self.assertRaises(inverse.Incompatible):
            inverse.Family(data, speed - R('.000001'), 1)
        for penalty in [R(0), p.diagnosis(self.z)['K_floor_Ah_per_A']]:
            surface = Surface(speed, penalty, 1)
            for x in self.z:
                surface = surface.observe(retime.Trial(x.h, retime.Meter.fixed(x.rate)), x.q)
        # The optional same-current zero stop changes the speed requirement.
        data.append(inverse.Reading(0, FAST, 0, 0))
        with self.assertRaises(inverse.Incompatible):
            inverse.Family(data, SLOW, 1)
        inverse.Family(data, self.z[0].q/self.z[0].stop, 1)

    def test_forecasts_and_rate_gap(self):
        for i in range(2, 5):
            self.assertGreaterEqual(p.predict(self.z[:i], self.z[i])[0], self.z[i].q)
        cap, i, j = p.predict(self.z[:-1], self.z[-1])
        self.assertEqual((i, j), (R(1), R(2)))
        self.assertAlmostEqual(float(cap), .3838736, places=7)
        a, b, c = self.z[-3:]
        slope = (b.q-a.q)/(b.stop-a.stop)
        gap = c.q-b.q-(c.stop-b.stop)*slope
        z = p.diagnosis(self.z)
        self.assertEqual(z['gap_floor_Ah'], gap)
        self.assertEqual(z['K_floor_Ah_per_A'], gap/(FAST-SLOW))
        self.assertAlmostEqual(float(gap), .4706868, places=7)
        self.assertGreater(c.q-cap, gap)
        self.assertEqual(p.acceleration(self.z, R(0), R(0), 1)['gap_floor_Ah'], gap)
        self.assertEqual(p.acceleration(self.z, R(0), R(0), 20)['gap_floor_Ah'], 0)

    def test_critical_error_and_sharp_repair(self):
        lo, hi = p.critical(self.z)
        self.assertEqual((lo*1000000, hi*1000000), (50231, 50232))
        self.assertEqual(p.diagnosis(self.z, lo)['a_min'], 30)
        self.assertFalse(p.repaired(self.z, lo)[0])
        ok, trials, knots = p.repaired(self.z, hi)
        self.assertTrue(ok)
        self.assertEqual(max(abs(x.q-y.q) for x, y in zip(self.z, trials)), hi)
        self.assertEqual(p.slopes(knots), sorted(p.slopes(knots), reverse=True))

    def test_corner_extremes(self):
        # Independent brute force in physical stop coordinates for the active
        # pair and the slow holdout under charge, clock and rate errors.
        e, dt, rel = R('.02'), R(1, 60), R('.01')
        z = p.diagnosis(self.z, e, dt, rel)
        gaps, slow_caps, ceilings = [], [], []
        htest = z['fast_start_min']/60
        for signs in product((-1, 1), repeat=8):
            r, s = FAST*(1+signs[0]*rel), SLOW*(1+signs[1]*rel)
            a, b, c = [Trial(t.h+dt*signs[k+2], rate, t.q+e*signs[k+5])
                       for k, (t, rate) in enumerate(zip(self.z[-3:], (r, r, s)))]
            self.assertGreaterEqual(htest-dt, c.h+(self.z[-1].q-e)*(1/s-1/r))
            if a.q > b.q:
                continue
            m = (b.q-a.q)/(b.stop-a.stop)
            gaps.append(c.q-b.q-m*(c.stop-b.stop))
            slow_caps.append((b.q+m*(c.h-b.stop))/(1-m/s))
            ceilings.append((b.q+m*(htest+dt-b.stop))/(1-m/r))
        self.assertEqual(z['gap_floor_Ah'], min(gaps))
        self.assertEqual(z['common_concave_upper_Ah'], max(slow_caps))
        self.assertEqual(z['flat_tail_fast_max_Ah'], max(ceilings))
        self.assertGreater(z['separation_Ah'], R('.22'))
        self.assertLess(p.diagnosis(self.z, 2*e, dt, rel)['separation_Ah'], 0)

    def test_maurer(self):
        groups = p.maurer()
        self.assertEqual(len(groups), 13)
        self.assertEqual(sum(map(len, groups.values())), 60)
        self.assertEqual(p.errors(groups[20, R('.2')])[0], R('3.09880'))
        self.assertEqual(p.errors(groups[100, R('.8')])[0], 0)
        self.assertEqual(sum(p.errors(g)[0]>R('.30') for g in groups.values()), 7)
        for (dod, rate), g in groups.items():
            # Use an arbitrary constant baseline, not the measured reference.
            a = [(t, q+25) for t, q in g]
            self.assertEqual(p.errors(g), p.errors(a))
            up, down = p.rise_fall(g, rate*100)
            knots = [(t+q/(rate*100), q) for t, q in a]
            self.assertTrue(all(p.first_stop(knots, Trial(t, rate*100, q)) for t, q in a))
            self.assertEqual((up, down), (max(0, max(p.slopes(knots))), max(0, -min(p.slopes(knots)))))
            # Check the sharp monotone repair against the general first-stop solver.
            err, conc, _, _ = p.errors(g)
            for e in ([err, err-R('.00001')] if err else [err]):
                data = [inverse.Reading(t, rate*100, q-e, q+e) for t, q in a]
                if e == err:
                    inverse.Family(data, rate*100, 100)
                else:
                    with self.assertRaises(inverse.Incompatible):
                        inverse.Family(data, rate*100, 100)
            triple_err = max((q+(w-q)*(s-t)/(u-t)-v)/2
                             for (t, q), (s, v), (u, w) in combinations(g, 3))
            self.assertEqual(conc, max(err, triple_err))
        with self.assertRaises(ValueError):
            p.rise_fall([(0, R(5)), (1, R(1))], R(4))

    def test_pulse_definition(self):
        d = pulse.Schedule(R('.2'), R(1), R(116))
        self.assertEqual([d.rests(R(q)) for q in ('0', '.2', '.20001', '.4')], [0, 0, 1, 1])
        self.assertEqual(d.demand(d.reach(R('.2'))+R('.9')), R('.2'))
        for x in pulse.load():
            for q in [R('.1'), R('.6'), R('2.4'), R('2.40001')]:
                self.assertEqual(x.demand(x.reach(q)), q)
        # Simultaneously at the smaller endpoint is already too late.
        a = pulse.Schedule(R('.2'), R(1), R(100))
        b = pulse.Schedule(R('.1'), R('.5'), R(110))
        self.assertEqual(a.reach(R('.45')), b.reach(R('.45')))
        self.assertIsNone(pulse.witness([a,b], R('.45'), R(0)))

    def test_pulse_bounds(self):
        data = pulse.load()
        for ref in [R(2), R('2.05'), R('2.10')]:
            error = R('1.5909')
            self.assertIsNone(pulse.witness(data, ref, error-R('.00001')))
            anchors = pulse.witness(data, ref, error)
            self.assertTrue(anchors)
            for d, (low, high) in zip(data, pulse.bands(data, ref, error)):
                q = pulse.first_charge(d, anchors)
                self.assertLessEqual(low, q)
                self.assertLessEqual(q, high)
                # Independent polygon replay at all slope changes of the
                # individual cones and all boundaries of the demand train.
                T = d.reach(q)
                edges = {R(0)} | {s for s, _ in anchors if s < T}
                for n in range(d.rests(q)+1):
                    t = n*(d.size/SLOW+d.pause)
                    edges.update(u for u in (t, t+d.size/SLOW) if u < T)
                def slack(t):
                    return min(y+SLOW*max(R(0), t-s) for s, y in anchors)-d.demand(t)
                self.assertEqual(slack(T), 0)
                self.assertTrue(all(slack(t)>0 for t in edges))
            floor, strict, stops = pulse.spread(data, ref)
            self.assertFalse(strict)
            self.assertEqual(floor/ref, R('.031818'))
            for d, _, q in stops:
                self.assertEqual(pulse.first_charge(d, pulse.size_anchors(d.size, floor, stops)), q)
            self.assertTrue(any(pulse.first_charge(
                d, pulse.size_anchors(d.size, floor-R('.0001'), stops)) < q for d, _, q in stops))

    def test_pulse_adversaries(self):
        series = pulse.load()
        ref = R('2.05')
        bad = list(pulse.opposing(series, ref))
        self.assertEqual(len(bad), 7)
        self.assertTrue(any(x['B_lead_to_A_min'] == 0 and x['B_stop_before_A_min'] < 0 for x in bad))
        self.assertEqual(max(bad, key=lambda row: row['gap_pp'])['B_lead_to_A_min'], 190)
        x = pulse.stress(series, R(1), R(0), R('.01'), R(1), R('.01'))
        self.assertGreater(x['B_lead_floor_min'], 105)
        self.assertEqual(x['gap_floor_pp'], R('1.1818'))
        x = pulse.stress(series, R(1), R('.01'), R('.01'), R(1), R('.01'))
        self.assertFalse(x['pair_rules_out_common_clock'])

    def test_rebuild(self):
        self.assertEqual(figure.svg(), (p.HERE/'clocks.svg').read_text())
        with tempfile.TemporaryDirectory() as tmp:
            p.generate(tmp)
            pulse.generate(Path(tmp))
            for f in Path(tmp).glob('*.csv'):
                self.assertEqual(f.read_bytes(), (p.HERE/f.name).read_bytes())


if __name__ == '__main__':
    unittest.main()
