import csv
from fractions import Fraction as Q
from math import inf
from unittest import TestCase, main

import audit
import bellman
import floor
import horizon
from enumerate_lp import project, schedules, union
from grid import adversaries, coverage, worst
from retime import Band, Meter, best_trial, extremes


class Independent(TestCase):
    def test_saved_and_crosschecked(self):
        for name, generator in [('domains', audit.domains), ('designs', audit.designs),
                                ('twins', audit.twin_reports), ('horizon', horizon.results),
                                ('floor', floor.results)]:
            self.assertEqual(generator(), (audit.HERE / (name + '.csv')).read_text())

    def test_bellman_and_timestamps(self):
        self.assertEqual(bellman.results(True), (audit.HERE / 'bellman.csv').read_text())

    def test_bellman_can_reject_both_signs(self):
        for stamped in (False, True):
            game = bellman.Sequence(65, 100, Meter(147, 153), stamped)
            value = game.value(0, 100, 3)
            for sign, message in ((-1, 'Worse report'), (1, 'Better start')):
                with self.assertRaisesRegex(AssertionError, message):
                    bellman.verify(game, Q(27, 20), Band(65), 3, value+Q(sign, 10**6))

    def test_ties_and_boundaries(self):
        self.assertEqual(len(schedules([(0, 1, 0, 1)]*4)), 75)
        self.assertEqual(project([(0, 2, 2, 2)], 0, 2, 2), [(0, 2, False, True)])
        self.assertEqual(project([(0, 2, 2, 2)], 0, 1, 2), [(1, 2, True, True)])
        self.assertEqual(project([(0, 2, 2, 2), (0, 1, 0, 0)], 0, 3), [])
        self.assertEqual(project([(0, 2, 0, None), (0, 1, 0, 0)], 0, 3), [(0, 0, True, True)])
        both_open = [(0, 1, True, False), (1, 2, False, True)]
        self.assertEqual(union(both_open), both_open)
        self.assertEqual(union(both_open + [(1, 1, True, True)]), [(0, 2, True, True)])

    def test_grid_can_reject_a_wrong_value(self):
        pp = list(adversaries(2, 1, 4, (2, 2, 0, 0)))
        self.assertEqual(worst(pp, 1), 1)
        self.assertEqual(coverage(pp, Q(1)), (0, inf))
        self.assertNotEqual(coverage(pp, Q(1001, 1000)), (0, inf))

    def test_greedy_choice_and_two_step_gain(self):
        with (audit.HERE / 'horizon.csv').open() as f:
            rows = [list(map(Q, r[:2]+r[3:])) for r in list(csv.reader(f))[1:]]
        for greedy, horizon_opt in zip(rows[::2], rows[1::2]):
            d, e, first, _, _, small, large, top = greedy
            tr = best_trial(Band(horizon.K), horizon.T,
                            Meter(horizon.SLOW, horizon.FAST, d, e))
            self.assertEqual(first, tr.start)
            challenge = extremes(Band(horizon.K), horizon.T, tr)
            self.assertEqual(challenge.report, e)
            self.assertEqual(large, top)
            self.assertLess(small, horizon_opt[-1])
            self.assertLess(horizon_opt[-1], top)

    def test_indistinguishability(self):
        # Substitute the closed-form stop into both fixed points, including
        # clipped and unclipped parts. K < slow implies uniqueness.
        for k, d, e in ((65, 0, 0), (65, Q(1, 60), Q(1, 4)), (65, 0, 30),
                        (0, 2, 1), (65, 1, 2), (12, 0, 55)):
            t, c = Q(3), Q(100)
            meter = 147, 153, d, e
            lo, hi, report = floor.indistinguishable(t, k, c, meter)
            w = floor.limit(k, c, meter)
            self.assertEqual(hi[0](t)-lo[0](t), w)
            for n in range(121):
                h = d + Q(n, 30)
                base = (c+k*(h-d-t))/(1-Q(k, 153))
                a, b = (max(0, min(c, x)) for x in (base-2*e, base))
                for (curve, rate, off), q in zip((lo, hi), (0, w) if w <= 2*e else (a, b)):
                    self.assertEqual(curve(h+off+Q(q, rate)), q)
                    self.assertLessEqual(abs(q-report(h)), e)

    def test_comparison_bound(self):
        k, c, t = 65, Q(100), horizon.T
        m = (147, 153, Q(1, 60), Q(1, 4))
        w = floor.limit(k, c, m)
        levels = [(Q(0), c)]
        for _ in range(6):
            children = []
            for a, b in levels:
                h, threshold, lower, upper = floor.comparison(t, k, c, m, a, b)
                self.assertGreaterEqual(h, m[2])
                self.assertEqual(lower[1]-lower[0], (b-a+w)/2)
                self.assertEqual(upper[1]-upper[0], (b-a+w)/2)
                q = threshold + m[3]
                # Earliest stop at the largest possible charge in the lower branch.
                self.assertLessEqual(q+k*max(0, t-h+m[2]-q/m[1]), lower[1])
                self.assertEqual(h+m[2]+(threshold-m[3])/m[0], t)
                children += [lower, upper]
            levels = children


if __name__ == '__main__':
    main()
