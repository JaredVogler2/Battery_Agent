"""Fast offline tests. Optional original-figure checks are in replay.py."""
from fractions import Fraction as F
from itertools import product
from math import exp
from pathlib import Path
from random import Random
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analyze as study
import reference as model
import separation as sep
import replay
from figure import render


class TestInputs(unittest.TestCase):
    def test_independent_source_guards(self):
        for k, r in study.CURRENT.items():
            self.assertEqual(len(r['sliding_240_to_600']), 361)
            for t in (240, 300, 360, 420, 450, 480, 600):
                self.assertEqual(study.at(k, t), r['sliding_240_to_600'][t-240])
            for t in (240, 300, 600):
                self.assertEqual(study.at(k, t), r['shift_'+str(t)][study.SHIFTS.index(0)])
        self.assertEqual([round(study.CURRENT[k]['first_positive_vertex_s'])
                          for k in study.CONDITIONS], [300, 439, 767, 2271])
        self.assertEqual([round(study.VOLTAGE[k]['last_s'])
                          for k in study.CONDITIONS], [691, 1070, 3011, 3600])
        lo, hi = study.SOFT['fig3_blue_minus_thin_mA']
        self.assertTrue(.431 < lo < .432 < hi < .433)
        self.assertEqual(study.SOFT['fig3_mA']['blue']['vertices'], 5558)

    def test_svg(self):
        from xml.etree import ElementTree
        svg = (study.HERE/'reference.svg').read_text()
        self.assertEqual(svg, render())
        self.assertEqual(len(ElementTree.fromstring(svg).findall('.//{*}polyline')), 4)

    def test_replay_path_join(self):
        lines = ['q 1 0 0 1 100 200 cm 0 0 m', '.2 .1 .8 .9 1 1 c',
                 'S 1 0 0 1 1 1 cm 0 0 m', '.3 .2 1 0 v', '.5 -.3 2 -1 y']
        self.assertEqual(replay.vertices(lines, 1, 5),
                         [(100., 200.), (101., 201.), (102., 201.), (103., 200.)])
        with self.assertRaises(ValueError):
            replay.check_sha(b'unrelated', replay.ARCHIVE)
        with self.assertRaises(ValueError):
            replay.window([(0, 1), (10, 4)], 10)

    def test_grant_and_extreme_comparators(self):
        cases = list(study.grant())
        self.assertAlmostEqual(cases[2]['gap_mA'], 13.39673)
        self.assertTrue(all(x['guarded_gap_mA'] > 0 for x in cases))
        self.assertGreater(cases[2]['extra_error_mA'], cases[-1]['extra_error_mA'])
        cases = {(r['cell'], r['start_s']): r for r in study.extreme()}
        self.assertEqual(len(cases), 60)
        for cell, _, _, peak in study.HARD_MAP:
            self.assertLess(abs(peak-cases[cell, 1]['peak_A']), .0001)
        self.assertEqual(cases['P1#5', .1]['ratio_to_label'], '')
        self.assertLess(cases['P1#10', .1]['lag_high_mOhm'], 2.6)
        self.assertAlmostEqual(cases['P1#10', 2]['apparent_mOhm'], 5.01, places=2)


class TestCurrent(unittest.TestCase):
    def test_calibration(self):
        self.assertAlmostEqual(study.coefficient(), .54337911)
        for h in (-.1, .5, 2.):
            ref = (-2, 3)
            true = model.estimate(ref, h, 4)
            self.assertAlmostEqual(model.tail_ratio(ref, true, 4), h)
        for gain, offset in product((.77, 1.1), (-.13, .45)):
            for k in study.TESTS:
                q, r = study.pair(k), study.pair('990')
                transform = lambda x: tuple(gain*u+offset for u in x)
                g = study.LABEL['990']
                pred = model.estimate(transform(q), model.tail_ratio(transform(r), g, study.V), study.V)
                self.assertAlmostEqual(pred, model.common_meter(q, r, g, study.V, gain, offset))
        with self.assertRaises(ValueError):
            model.tails([(0, .1)], .05, [4], [1])

    def test_primary_and_exploratory(self):
        group = list(study.current_rows())
        for method, worst in [('shape', .04437967), ('add_clip', .08330581),
                              ('direct_clip', .69035154), ('third', .0258619)]:
            select = [r for r in group if r['method'] == method and r['end_s'] == 600]
            self.assertEqual(sum(r['matches'] for r in select), 2 if method == 'direct_clip' else 3)
            self.assertAlmostEqual(max(abs(r['error_mS']) for r in select), worst)
        self.assertTrue(all(r['matches'] for r in study.dual()))
        self.assertLess(study.coefficient(t=2400), 0)
        self.assertTrue(all(r['first'] != r['run'] != r['second'] for r in study.dual()))
        self.assertTrue(all(r['run'] != 'open' for r in study.voltage_stress()))
        self.assertAlmostEqual(max(abs(r['error_mS']) for r in study.dual()), .1355277)
        self.assertAlmostEqual(next(r['estimate_uA'] for r in study.aged()
                                    if r['method'] == 'third'), 739.53519899)
        self.assertTrue(any(r['trace'] == 'open' and r['end_s'] == 600 and not r['matches']
                            for r in study.voltage_rows()))

    def test_exact_corners(self):
        error = .02
        # Direct product of all four current errors and independent V and R errors.
        for k in study.TESTS:
            a, b = study.pair(k)
            x, y = study.pair('990')
            values = []
            for i, j, u, w, f, v, l in product((-1, 1), repeat=7):
                h = ((study.V+v*.0001)*1000/(990*(1+.01*l))-(y+w*error))/(y-x+error*(w-u))
                values.append(((1+h)*(b+j*error)-h*(a+i*error))/(study.V+f*.0001))
            lo, hi = study.robust(0, error)[k]
            self.assertAlmostEqual(lo, min(values))
            self.assertAlmostEqual(hi, max(values))
        for name, limit in [('shape', .05350712), ('third', .15071052), ('add', .46112232)]:
            self.assertAlmostEqual(study.error_limit(3, name), limit)
        for corr in (False, True):
            cases = []
            for signs in product((-1, 1), repeat=7):
                z = []
                for k, j in zip(('open', '990', '3227'), (0, 2, 4)):
                    z.append([study.at(k, t, study.VOLTAGE)+.05*signs[j+i] for i, t in enumerate((290, 600))])
                r, q = [z[0][1]/y - (z[0][0]/x if corr else 1) for x, y in z[1:]]
                cases.append(q/r*1000/990/(1+.01*signs[6]))
            lo, hi = study.voltage_box('3227', 0, .05, corr)
            self.assertAlmostEqual(lo, min(cases))
            self.assertAlmostEqual(hi, max(cases))


class TestLimits(unittest.TestCase):
    def test_exact_matching_upper_and_lower_bounds(self):
        weights, a, b, diff, radius = sep.certificate()
        self.assertAlmostEqual(float(radius), .3609866593)
        self.assertEqual(set(weights), {240, 588, 600})
        # A single vector equal to the midpoint of two admissible histories
        # lies in both closed balls. This also obstructs nonlinear rules.
        for t in sep.TIME:
            positive = a*sep.R['open'][t] + (1-a)*sep.R['990'][t] + sep.D
            blank = b*sep.R['555'][t] + (1-b)*sep.R['3227'][t]
            self.assertEqual(positive-blank, diff[t])
            self.assertLessEqual(abs(positive-blank), 2*radius)
            if t in weights:
                self.assertEqual(diff[t], 2*radius*(1 if weights[t] > 0 else -1))
            self.assertLess(sep.evaluate({t: F(1)})[0], 0)
        self.assertGreater(sep.strongest_single(sep.K[:-1])[0], radius)
        self.assertGreater(sep.evaluate({240: F(-1, 3), 600: F(4, 3)})[0], radius*F(98, 100))

    def test_three_read_aliases(self):
        for r in study.inverse():
            y = [study.at(r['run'], t) for t in (300, 450, 600)]
            self.assertGreater(r['plateau_mA'], r['lower_mA'])
            self.assertLess(r['pred_900_mA']-r['actual_900_mA'], .5)
            for j, target in enumerate(y):
                self.assertAlmostEqual(target, r['plateau_mA'] -
                                       r['w0_mA']*r['q0']**j-r['w1_mA']*r['q1']**j)
        self.assertEqual(model.decay_bound(-3, -1, 0), 1)
        with self.assertRaises(ValueError):
            model.decay_bound(-1, 0, 1)

    def test_hidden_charge_bound(self):
        rng = Random(773)
        delta, err, t = float(sep.D), .02, 600
        tau, need = model.hidden_stock(delta, err, t)
        self.assertAlmostEqual(need, 7.13219339)
        self.assertAlmostEqual(delta-(delta+err)*exp(-t/tau), err)
        self.assertAlmostEqual((delta+err)*tau/3600, need)
        # Random positive mixtures satisfying the initial and final tolerance.
        feasible = 0
        for _ in range(800):
            total = delta+err*(2*rng.random()-1)
            w = rng.random()
            a, b = 10**rng.uniform(3, 6), 10**rng.uniform(3, 6)
            if total*(w*exp(-t/a)+(1-w)*exp(-t/b)) >= delta-err:
                feasible += 1
                self.assertGreaterEqual(total*(w*a+(1-w)*b)/3600, need)
        self.assertGreater(feasible, 50)

    def test_saved_reports(self):
        for fn in study.REPORTS:
            with self.subTest(fn=fn.__name__):
                self.assertEqual((study.HERE/(fn.__name__+'.csv')).read_text(),
                                 study.tabulate(list(fn())))


if __name__ == '__main__':
    unittest.main()
