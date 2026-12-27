"""A16–A23. Offline forecast, timing and certificate checks."""
import unittest
from collections import defaultdict
from statistics import mean
from unittest.mock import patch

import availability as av
import intermittent as pulse
import rate_change
import rate_error as rate
import rate_sensitivity as sensitivity
from voltage import table


class ForecastTests(unittest.TestCase):
    def test_offline_artifacts(self):
        # Each default run recomputes and checks the committed tables in memory.
        for module in (av, pulse, rate_change, rate, sensitivity):
            with self.subTest(module=module.__name__):
                module.run()

    def test_rest_eligibility_and_completed_priors(self):
        def row(name, start, end, **changes):
            base = dict(cell='A', protocol='test', record=name, pause_h=1.9,
                        pause_abs_mAh=.01, discharge_C=25, excluded='', last_V=2.5,
                        arrival_Wh=1., ref_Wh=2., integral_Wh=1.,
                        start=f'2024-01-{start:02}', end=f'2024-01-{end:02}')
            return dict(base, **changes)

        training = [row('one', 1, 2, cell='X', last_V=2., arrival_Wh=.6),
                    row('two', 1, 3, cell='Y', last_V=3., arrival_Wh=1.4)]
        pool = [row('old', 1, 2), row('cutoff', 3, 4, excluded='later failure'),
                row('hot', 5, 6, discharge_C=36), row('short', 7, 8, pause_h=1.899, excluded='short'),
                row('dirty', 9, 10, pause_abs_mAh=.0101, excluded='rest'),
                row('other', 11, 12, cell='B'), row('end_tie', 11, 13),
                row('target', 13, 14, excluded='integration error', discharge_C=15),
                row('future', 15, 16, discharge_C=35)]

        def run(filtered):
            return {r['record']: r for r in av.forecast(pool[::-1], training, filtered)}

        raw, filtered = run(False), run(True)
        self.assertEqual(set(raw), {'hot', 'other', 'end_tie', 'target', 'future'})
        self.assertEqual(set(filtered), set(raw)-{'hot'})
        self.assertEqual(raw['target']['prior'], 'hot')
        self.assertEqual(filtered['target']['prior'], 'old')
        self.assertEqual(filtered['future']['prior'], 'end_tie')
        self.assertEqual(filtered['other']['prior'], '')
        # A retrospective failure can be a forecast target but not a later prior.
        self.assertEqual(filtered['target']['excluded'], 'integration error')
        pool[-2].update(arrival_Wh=30, ref_Wh=40, integral_Wh=50)
        pool[-1].update(arrival_Wh=60, last_V=1.5)
        changed = run(True)['target']
        for key in ('lookup', 'linear', 'previous', 'scaled', 'corrected'):
            self.assertEqual(filtered['target'][key], changed[key])

    def test_archive_partition(self):
        fresh, all_rows = av.inventory()
        self.assertEqual((len(fresh), len(all_rows)), (503, 818))
        used = {r['record'] for r in table('cycling_inputs') if r['cohort']=='cycling'}
        used.update(r['record'] for r in table('repeat_inputs'))
        self.assertEqual({r['record'] for r in fresh}, {r['record'] for r in all_rows}-used)

    def test_voltage_ties_and_clamping(self):
        estimate = pulse.interpolator([(3., 7.), (2., 4.), (1., 1.), (2., 2.), (3., 5.)])
        self.assertEqual([estimate(x) for x in (0., 1., 2., 2.5, 3., 4.)],
                         [1., 1., 3., 4.5, 6., 6.])
        with self.assertRaises(ValueError):
            pulse.interpolator([(2., 3.), (2., 4.)])

    def test_signed_taper_and_suffix(self):
        # The last discharge contains a small amount of reverse energy in line 74.
        lines = [64, 65, 66, 67, 68, 69, 72, 73, 74, 75, 76, 72, 73, 74]
        wh = [0, 0, 2, 0, 0, 0, 0, .1, .9, 0, 0, 0, .04, -.01]
        blocks, balance = [], sum(wh)
        for t, (n, w) in enumerate(zip(lines, wh)):
            balance -= w
            blocks.append(dict(n=n, dt=.5, absolute_mAh=0., wh=w, ah=w/2, iah=w/2, iwh=w,
                               e=balance, q=balance/2, t=t, temp=25, median_A=-1., v=3., i=-1.))

        def observe(seq):
            return list(pulse.observe(seq, 'A', 25, '1C'))

        rows = observe(blocks)
        self.assertEqual([r['prior_line'] for r in rows], [65, 68, 76])
        for r, expected in zip(rows, [3.03, 1.03, .03]):
            self.assertAlmostEqual(r['actual'], expected)
        self.assertAlmostEqual(rows[-1]['pulse_Wh'], .03)
        with self.assertRaises(ValueError):
            observe(blocks[:-1])
        with self.assertRaisesRegex(ValueError, 'counter discontinuity'):
            observe(blocks[:4]+[dict(blocks[4], e=0)]+blocks[5:])
        for index, change in [(0, dict(dt=.3)), (1, dict(absolute_mAh=.011)), (2, dict(wh=-.1))]:
            trial = blocks.copy()
            trial[index] = dict(trial[index], **change)
            with self.assertRaisesRegex(ValueError, 'pause or sign'):
                observe(trial)

    def test_pulse_subsets_and_cell_weighting(self):
        rows = list(pulse.predict())
        self.assertEqual(len(rows), 1471)
        scores = {(s['chamber'], s['rate'], s['subset']): s for s in pulse.report(rows)
                  if s['method']=='lookup'}
        for chamber in pulse.CHAMBERS:
            for label in pulse.RATES:
                report = {subset:s for (t, r, subset), s in scores.items()
                          if t==chamber and r==label}
                full = report['all']
                for first, second in [('high', 'after_discharge'), ('inside', 'outside')]:
                    self.assertEqual(report[first]['records']+report[second]['records'],
                                     full['records'])
                self.assertEqual(report['high']['records'], 4)
                grouped = defaultdict(list)
                for r in rows:
                    if (r['chamber'], r['rate']) == (chamber, label):
                        grouped[r['cell']].append(r['lookup']-r['actual'])
                self.assertEqual(set(grouped), set(pulse.CELLS))
                self.assertAlmostEqual(full['mae_Wh'], mean(mean(map(abs, es)) for es in grouped.values()))
                self.assertAlmostEqual(full['bias_Wh'], mean(map(mean, grouped.values())))
                self.assertEqual(full['above_025'], sum(e>.25 for es in grouped.values() for e in es))

    def test_staircase_requires_prior_history(self):
        observed = table('intermittent_inputs')
        first = observed[0]
        same = [r for r in observed if (r['cell'], r['chamber']) == (first['cell'], first['chamber'])]
        end = max(float(r['time_h']) for r in same if r['rate']=='0.1C')
        fast = next(r for r in same if r['rate']=='1C')
        fast['time_h'] = end
        with patch.object(pulse, 'table', side_effect=lambda k: observed if k=='intermittent_inputs' else table(k)):
            with self.assertRaisesRegex(ValueError, 'prior must precede'):
                list(pulse.predict())


class RateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = list(rate.split())
        cls.voltage = [r for r in cls.rows if r['match']=='voltage']
        cls.fits, cls.predictions, _ = rate.compare(cls.voltage)

    def test_charge_voltage_partition(self):
        self.assertEqual(rate.parts(6, 2, 3, 1), (3, 0))
        self.assertEqual(rate.parts(6, 2, 4, 2), (0, 2))
        with self.assertRaises(ValueError):
            rate.parts(2, 0, 4, 1)
        groups = defaultdict(list)
        for r in self.rows:
            groups[r['cell'], r['chamber']].append(r)
            q, v = rate.parts(r['actual'], r['actual_Ah'], r['stair'], r['prior_Ah'])
            self.assertAlmostEqual(r['charge_Wh'], -q)
            self.assertAlmostEqual(r['voltage_Wh'], -v)
            self.assertAlmostEqual(q+v, r['actual']-r['stair'])
        self.assertEqual(len(groups), 24)
        self.assertEqual(len(self.voltage), 496)
        for rows in groups.values():
            full, = [r for r in rows if r['match']=='full']
            pulses = [r for r in rows if r['match']=='voltage']
            self.assertEqual(full['record'], pulses[0]['record'])
            self.assertFalse(full['interior'])
            self.assertEqual([r['interior'] for r in pulses], [False]+[True]*(len(pulses)-2)+[False])

    def test_minimax_bound_by_interval_intersection(self):
        # For a trial error e, every positive input demands a scale in
        # [(actual-e)/stair, (actual+e)/stair]. No pair enumeration here.
        for fit in self.fits:
            held, temp = fit['held'], fit['chamber']
            rows = [r for r in self.voltage if r['cell'] != held and
                    (held=='none' or r['chamber'] in rate.ANCHORS) and
                    (temp=='pooled' or r['chamber']==temp)]
            self.assertEqual(len(rows), fit['n'])
            bound, scale = fit['bound_Wh'], fit['scale']
            errors = {r['record']: scale*r['stair']-r['actual'] for r in rows}
            self.assertAlmostEqual(max(map(abs, errors.values())), bound)
            pair = sorted(errors[fit[key]] for key in ('first', 'second'))
            self.assertAlmostEqual(pair[0], -bound)
            self.assertAlmostEqual(pair[1], bound)
            for e, possible in [(bound-1e-7, False), (bound+1e-7, True)]:
                left = max((r['actual']-e)/r['stair'] for r in rows)
                right = min((r['actual']+e)/r['stair'] for r in rows)
                self.assertEqual(left <= right, possible)
        sample = [dict(record='a', stair=1., actual=2.), dict(record='b', stair=2., actual=4.)]
        self.assertEqual(rate.minimax(sample)['bound_Wh'], 0.)
        with self.assertRaises(ValueError):
            rate.minimax(sample[:1])
        with self.assertRaises(ValueError):
            rate.minimax([sample[0], dict(sample[1], stair=0.)])

    def test_no_held_or_test_chamber_fit(self):
        self.assertEqual(rate.ANCHORS, (10, 25, 45))
        self.assertEqual(rate.TEST, (20, 30, 35))
        expected = {r['record'] for r in self.voltage if r['chamber'] in rate.TEST}
        self.assertEqual(len(self.predictions), len(expected))
        self.assertEqual({r['record'] for r in self.predictions}, expected)
        for held in pulse.CELLS:
            fit = rate.train(self.voltage, held)
            contaminated = [dict(r, actual=1e3, stair=.001)
                            if r['cell']==held or r['chamber'] in rate.TEST else r for r in self.voltage]
            self.assertEqual(rate.train(contaminated, held), fit)
            for r in self.predictions:
                if r['cell'] != held:
                    continue
                t = r['chamber']
                a, b = (10, 25) if t < 25 else (25, 45)
                factor = ((b-t)*fit[a]['scale']+(t-a)*fit[b]['scale'])/(b-a)
                self.assertAlmostEqual(r['adjusted'], factor*r['stair'])
                self.assertAlmostEqual(r['pooled'], fit['pooled']['scale']*r['stair'])

    def test_extrema_and_sensitivity(self):
        curve = ([1., 2., 3., 4.], [3., 7., 1., 5.])
        for center, radius, expected in [(2.5, .75, (1., 7.)), (1.5, .25, (4., 6.)),
                                         (3., 0., (1., 1.)), (0., .5, (3., 3.)),
                                         (4., 1., (1., 5.)), (8., 1., (5., 5.))]:
            self.assertEqual(sensitivity.extremes(*curve, center, radius), expected)
        cases = list(sensitivity.assess())
        for held in pulse.CELLS:
            rows = [r for r in cases if r['held']==held]
            self.assertEqual({r['omitted'] for r in rows}, (set(pulse.CELLS)-{held}) | {'none'})
            keep = {(r['mV'], r['deg_C']):r for r in rows if r['omitted']=='none'}
            base = keep[0, 0]
            errors = [abs(r['adjusted']-r['actual']) for r in self.predictions if r['cell']==held]
            self.assertAlmostEqual(base['worst_mae_Wh'], mean(errors))
            self.assertAlmostEqual(base['max_abs_Wh'], max(errors))
            self.assertEqual(base['outside'], sum(e > .1 for e in errors))
            for (v, t), row in keep.items():
                for (w, u), larger in keep.items():
                    if v <= w and t <= u:
                        for key in ('worst_mae_Wh', 'max_abs_Wh', 'outside'):
                            self.assertLessEqual(row[key], larger[key]+1e-12)


if __name__ == '__main__':
    unittest.main()
