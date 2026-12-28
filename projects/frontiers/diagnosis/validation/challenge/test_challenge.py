"""Run offline via python3 -B test_challenge.py. Optional source switches in README."""
from itertools import combinations
from random import Random
import os
from pathlib import Path
from statistics import median
import unittest

import study as s
import floors
import figure


class Arithmetic(unittest.TestCase):
    def test_nominal_and_alias(self):
        # A common Q multiplier 1.1, known exposures, g=5 exactly.
        q = (100., 50., 150.)
        t = s.Trace((105., 150., 295.), (1., 3., 7.), (), ())
        lines = s.contrasts(t, q)
        g, e = s.minimax(lines)
        self.assertAlmostEqual(g, 5.)
        self.assertAlmostEqual(e, 0.)
        # Change exposures so every J_i/Q_i agrees. No information about g.
        same = s.Trace((100., 150., 300.), (1., 1.5, 3.), (), ())
        self.assertEqual(s.interval(s.contrasts(same, q), 0.), (0., s.inf))
        self.assertRaises(ValueError, s.minimax, s.contrasts(same, q))
        # Midpoint construction attains the necessary ambiguity threshold.
        required = 5 * max(abs(b) for a, b in lines)
        self.assertAlmostEqual(s.error(lines, 0), required)
        self.assertAlmostEqual(s.error(lines, 10), required)

    def test_elimination(self):
        rng = Random(82)
        for _ in range(250):
            d = sorted(rng.random()+k for k in range(3))
            j = sorted(rng.random()+k for k in range(3))
            tr = s.Trace(tuple(d), tuple(j), (), ())
            q = tuple(rng.uniform(.5, 1.5) for _ in range(3))
            g = rng.uniform(0, 4)
            e = rng.uniform(0, 2)
            samples = [(a+g*b)/c for a, b, c in zip(s.diff(d), s.diff(j), q)]
            k_min, k_max = max(0., max(samples)-e), min(samples)+e
            for fixed in (False, True):
                low, high = s.interval(s.contrasts(tr, q, fixed), e)
                feasible = (k_min <= 1 <= k_max) if fixed else (k_min <= k_max)
                self.assertEqual(feasible, low <= g <= high)

    def test_bisection_vs_all_vertices(self):
        rng = Random(11)
        for _ in range(90):
            lines = [(rng.uniform(-2, 2), rng.uniform(-.2, .2)) for k in range(8)]
            signed = lines + [(-a, -b) for a, b in lines]
            candidates = [0.] + [(c-a)/(b-d) for (a, b), (c, d) in
                                 combinations(signed, 2) if d != b]
            best = min(s.error(lines, g) for g in candidates if g >= 0)
            g, e = s.minimax(lines)
            self.assertAlmostEqual(best, e, places=10)
            self.assertAlmostEqual(s.error(lines, g), best, places=10)

    def test_unknown_common_hold(self):
        # An unknown common choice can change which observation proves the limit.
        rows = [dict(cell=1, cycle=k, D3=90., J3=1., right_delta3=u,
                     D_min=81., D_max=99., J_min=.9, J_max=1.1, ohms='')
                for k, u in [(1, -9.), (2, 9.)]]
        self.assertEqual(floors.requirement(rows, 'holds'), 100.)
        self.assertEqual(floors.first(rows, 'holds', 101.), 2)
        self.assertEqual(floors.first(rows, 'holds', 100.), '')
        self.assertEqual(floors.requirement(rows, 'box'), 110.)
        self.assertEqual(floors.ceiling(rows, 'box')[0], 81.)

    def test_regression_and_causal_prefix(self):
        x = [(1., k, k**2) for k in range(1, 12)]
        y = [3.+2.*k-k**2 for k in range(1, 12)]
        for a, b in zip((3, 2, -1), s.regression(x, y)):
            self.assertAlmostEqual(a, b)
        z = s.read('training')
        fit = s.calibrate([(s.measurements(r), s.label(r)) for r in z])
        r = z[2]
        altered = dict(r, cell='UNKNOWN', cycle='?', seconds='?', ohms='?',
                       **{k+'3': '' for k in ('D','J','H','right_delta','seen_s')})
        self.assertEqual(s.individual(s.measurements(r), fit, 1),
                         s.individual(s.measurements(altered), fit, 1))


class Archive(unittest.TestCase):
    def test_results(self):
        s.verify()
        floors.verify()
        self.assertEqual(figure.svg(), (s.HERE/'challenge.svg').read_text())

    def test_exploratory_floor(self):
        data = [r for r in s.read('life') if int(r['cycle']) <= 20 and r['cell'] != '66']
        maximum = floors.ceiling(data, 'trapezoid')[0]
        cell = [r for r in data if r['cell'] == '62']
        minimum = floors.requirement(cell, 'trapezoid')
        self.assertAlmostEqual((maximum-minimum)/2, 10.33388896667, places=6)
        self.assertEqual(floors.first(cell, 'trapezoid', 1943.3), 2)
        self.assertEqual(floors.first(cell, 'trapezoid', 1922.65), 19)
        self.assertEqual(floors.first(cell, 'trapezoid', minimum), '')
        self.assertLess(floors.ceiling(data,'box')[0], floors.requirement(cell,'box'))

    def test_counter_and_time_collapse(self):
        training = s.read('training')
        eligible = [r for r in training if not int(r['run_issues'])]
        self.assertEqual(len(eligible), 418)
        outside = [(r['cell'],r['cycle']) for r in eligible
                   if abs(float(r['pulse_D']) - float(r['D3'])) > float(r['radius'])]
        self.assertEqual(outside, [('48','23')])
        for k in ('width_first', 'width_last'):
            self.assertGreater(median(float(r[k]) for r in training), 140)

    def test_witness(self):
        weights = [float(r['Q_inc']) for r in s.read('calibration')]
        life = s.read('life')
        witnesses = s.read('witness')
        self.assertEqual(len(witnesses), 12)
        for w in witnesses:
            # Independent rowwise calculation, using cumulative columns directly.
            worst = -1.
            for r in life:
                if r['cell'] != w['cell'] or not r['D3']:
                    continue
                def increments(key):
                    x = [0] + [float(r[key+str(i)]) for i in (1,2,3)]
                    return [(v-u)/q for u, v, q in zip(x, x[1:], weights)]
                values = increments('D')
                worst = max(worst, (max(values)-min(values))/2)
                if r['cycle'] == w['witness']:
                    i, j = [int(k)-1 for k in w['pair']]
                    y = increments('J')
                    a, b = (values[i]-values[j])/2, (y[i]-y[j])/2
            self.assertAlmostEqual(abs(a), worst, places=9)
            self.assertAlmostEqual(float(w['b']), b, places=9)
            self.assertGreater(a*b, 1.e-6)

    def test_coverage_and_capacity(self):
        training, life = s.read('training'), s.read('life')
        self.assertEqual((len(training), len(life)), (420, 5100))
        self.assertEqual(len(set(r['cell'] for r in training)), 15)
        self.assertFalse(set(r['cell'] for r in training) & set(r['cell'] for r in life))
        self.assertEqual(sum(not r['D3'] for r in life), 38)
        self.assertEqual(sum(not r['D2'] for r in life), 3)
        self.assertTrue(all(r['D3'] for r in life if int(r['cycle']) <= 100))
        self.assertTrue(all(r['inventory'] == r['terminal'] for r in life))
        self.assertTrue(all(float(r['inventory']) >= s.label(r) for r in life))
        for r in life:
            if r['D_min']:
                self.assertLessEqual(float(r['D_min']), float(r['D3']))
                self.assertGreaterEqual(float(r['D_max']), float(r['D3']))
                self.assertLessEqual(float(r['J_min']), float(r['J3']))
                self.assertGreaterEqual(float(r['J_max']), float(r['J3']))
        early = [r for r in life if r['cell'] != '66' and int(r['cycle']) <= 20]
        for g in (0, 10, 50):
            self.assertLessEqual(min(floors.charge(r, g, 'lower') for r in early),
                                 min(floors.charge(r, g, 0) for r in early))
        self.assertEqual(sum(r['cell'] == '67' for r in life), 300)
        self.assertLess(median(float(r['width']) for r in training), 3)
        self.assertGreater(median(float(r['width']) for r in life), 110)


class Optional(unittest.TestCase):
    def test_numeric_extraction(self):
        try:
            import numpy as np
        except ImportError:
            self.skipTest('NumPy optional')
        import extract
        rng = np.random.default_rng(13)
        for _ in range(100):
            a = np.r_[0., np.cumsum(rng.uniform(-3, 2, 9))]
            j = np.r_[0., np.cumsum(rng.uniform(.5, 3, 9))]
            exact = min((11+a[q]-a[p])/(j[q]-j[p]) for p,q in combinations(range(10),2))
            got = extract.upper_limit(a, j, 11)
            self.assertAlmostEqual(got, -1 if exact < 0 else exact, places=9)
        current = np.array([0., -.7, -5., 0., -.6, -5., 0., -.6, -5., 0., -.6])
        voltage = np.array([4.17,4.1,3.8,3.89,3.7,3.6,3.59,3.4,3.1,3.45,3.4])
        self.assertEqual(list(extract.rest_indices(current)), [0,3,6,9])
        markers = extract.landmarks(current, voltage)
        self.assertEqual([(a,b) for a,b,f in markers], [(0,3),(3,6),(6,9)])
        anchors = extract.rest_indices(current)
        grid = np.arange(len(current), dtype=float)
        left, right, _, _ = extract.moving_marker(anchors, voltage, grid, grid, grid, grid)
        for _ in range(100):
            noise = rng.uniform(-.003, .003, len(current))
            a,b,t = extract.landmarks(current, voltage+noise)[2]
            self.assertLessEqual(left, a+t*(b-a))
            self.assertLessEqual(a+t*(b-a), right)

    @unittest.skipUnless(os.environ.get('CUI_CHALLENGE_TRAINING'), 'external training archive')
    def test_raw_training(self):
        import extract
        folder = Path(os.environ['CUI_CHALLENGE_TRAINING'])
        extract.verify('training', list(extract.calibration(folder)))

    @unittest.skipUnless(os.environ.get('CUI_CHALLENGE_LIFE'), 'external full-life directory')
    def test_raw_life(self):
        import extract
        extract.verify_life(Path(os.environ['CUI_CHALLENGE_LIFE']))


if __name__ == '__main__':
    unittest.main()
