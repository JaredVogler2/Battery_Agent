"""Independent enumerations, adversarial examples and denominator checks."""
from collections import Counter
import csv
from fractions import Fraction as Q
from io import StringIO
from itertools import combinations, product
from math import comb, log10
import unittest

import audit
import grouping
import planning
import screen
import trial


class ReportTests(unittest.TestCase):
    def run_report(self, values, cutoff='1.25'):
        text = 'recipe,reading_id,k_mS_cm\n'+''.join(
            f'R,{i},{v}\n' for i, v in enumerate(values))
        return screen.report(StringIO(text), cutoff)[0]

    def test_strict_boundary_and_decimals(self):
        x = self.run_report(['1.2499999999999999999999', '1.25', '2', '1.25'])
        self.assertEqual((x['low'], x['mixed'], x['repeated_mixed']), (1, 1, 0))
        self.assertEqual(x['minimum'], '1.2499999999999999999999')
        self.assertEqual(x['min_other'], '1.25')
        self.assertEqual(x['second'], x['penultimate'])
        self.assertEqual(self.run_report([1])['repeated_gap'], '')
        self.assertEqual(self.run_report([1, 1, 2, 2])['repeated_gap'], '2')

    def test_extremes_are_sufficient(self):
        for n in range(1, 8):
            for v in product((1, 2, 3), repeat=n):
                row = screen.summary('x', list(map(Q, v)), Q(2))
                for t in (1, Q(3, 2), 2, Q(5, 2), 3, 4):
                    lows = sum(x < t for x in v)
                    self.assertEqual(0 < lows < n, Q(row['minimum']) < t <= Q(row['maximum']))
                    self.assertEqual(min(lows, n-lows) >= 2,
                                     n >= 4 and Q(row['second']) < t <= Q(row['penultimate']))

    def test_invalid_records(self):
        for v in ([''], [0], [-1], ['NaN'], ['<1'], ['inf'], ['2/3'], []):
            with self.assertRaises(ValueError):
                self.run_report(v)
        for body in ('R,x,1\nR,x,2', 'R,x,2,3', 'R,x', ',x,4'):
            with self.assertRaises(ValueError):
                screen.report(StringIO('recipe,reading_id,k_mS_cm\n'+body), 1)
        with self.assertRaises(ValueError):
            screen.report(StringIO('k_mS_cm\n1\n'), 1)


class ArchiveTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = {k: list(csv.DictReader(StringIO(v))) for k, v in audit.files().items()}
        cls.all_data, cls.readings = audit.readings()

    def test_peer_special_cases(self):
        for vals, expected in [([1], [1]), ([1, 2], []), ([1, 1, 2], [1, 1]),
                               ([1, 1, 2, 2], [1, 1, 2, 2]),
                               ([1.2, 1.3, 2], [1.2, 1.3])]:
            self.assertEqual(audit.peer(vals), expected)
        self.assertTrue(audit.near(Q('1.2589254'), Q(1)))
        self.assertFalse(audit.near(Q('1.2589255'), Q(1)))

    def test_all_subsets_against_logarithmic_rule(self):
        source = {}
        for collection in self.all_data.values():
            for c in collection:
                source.setdefault(c.recipe, []).append(float(self.readings[c.trace]))
        rows = self.files['subsets.csv']
        self.assertEqual({r['recipe'] for r in rows},
                         {rid for rid, z in source.items() if min(z) < 1.25 <= max(z)})
        for r in rows:
            v = source[r['recipe']]
            k = int(r['draw'])
            totals = Counter()
            for sample in combinations(v, k):
                keep = set()
                for i, j in combinations(range(k), 2):
                    if abs(log10(sample[i])-log10(sample[j])) <= .1:
                        keep.update([i, j])
                y = list(sample) if k == 1 else [sample[i] for i in keep]
                label = (not y and 'empty' or min(y) >= 1.25 and 'other_only'
                         or max(y) < 1.25 and 'low_only' or 'mixed')
                totals[label] += 1
            self.assertEqual(sum(totals.values()), int(r['subsets']))
            for key in ('empty', 'low_only', 'other_only', 'mixed'):
                self.assertEqual(totals[key], int(r['after_'+key]))
            l = int(r['low'])
            self.assertEqual(int(r['before_mixed']),
                             comb(len(v), k)-comb(l, k)-comb(len(v)-l, k))
            if r['separated'] == '1' and k <= 3:
                self.assertEqual(totals['mixed'], 0)

    def test_three_and_four_reading_counts(self):
        def tally(scope, k, omit=()):
            rows = [r for r in self.files['subsets.csv']
                    if r['domain'] == scope and int(r['draw']) == k and r['recipe'] not in omit]
            return [sum(int(r[key]) for r in rows)
                    for key in ('subsets', 'before_mixed', 'after_mixed', 'after_empty')]
        self.assertEqual(tally('Y_band', 3), [228, 170, 0, 7])
        self.assertEqual(tally('Y_band', 4, ['Y060']), [240, 214, 85, 0])
        self.assertEqual(tally('Y_other', 3), [113, 67, 16, 18])
        self.assertEqual(tally('R_other', 3), [40, 29, 16, 0])

    def test_ranking_and_optimal_errors(self):
        rows = self.files['ranking.csv']
        self.assertEqual((len(rows), sum(int(r['n']) for r in rows)), (78, 497))
        self.assertEqual(sum(int(r['low']) for r in rows), 22)
        seen = {r['recipe'] for r in rows if int(r['mixed'])}
        self.assertEqual(seen, {'Y051', 'Y052', 'Y053', 'Y054', 'Y055', 'Y060'})
        for field in ('rank_error', 'rank_span'):
            self.assertEqual({r['recipe'] for r in rows if int(r[field]) <= 6}, seen)
        self.assertEqual(sum(int(r['errors_unavoidable']) for r in rows), 14)
        tradeoffs = self.files['tradeoffs.csv']
        self.assertEqual(len({r['labelled_low'] for r in tradeoffs}), 64)
        self.assertEqual(min(int(r['errors_if_label_all']) for r in tradeoffs), 14)
        self.assertEqual(min(int(r['other_in_flagged']) for r in tradeoffs if r['missed']=='0'), 20)
        rules = {r['rule']: r for r in self.files['rules.csv']}
        self.assertEqual(rules['median_below']['errors_if_label_all'], '14')
        self.assertEqual(rules['archived_fit_below']['missed'], '11')
        self.assertEqual(rules['archived_fit_below']['other_in_flagged'], '5')
        self.assertEqual(rules['six_lowest_fits']['mixed'], '4')

    def test_threshold_endpoints(self):
        rows = self.files['thresholds.csv']
        self.assertEqual(len(rows), 63)
        self.assertEqual([(r['low_A'], r['low_B']) for r in rows[::62]], [('0','0'), ('36','26')])
        for a, b in zip(rows, rows[1:]):
            self.assertEqual(a['right_included'], b['left_excluded'])
            self.assertEqual(sum(int(b[k])-int(a[k]) for k in ('low_A', 'low_B')), 1)
        r, = [r for r in rows if Q(r['left_excluded'] or 0) < grouping.CUT
              <= Q(r['right_included'] or 100)]
        self.assertEqual((r['low_A'], r['low_B']), ('21', '1'))
        self.assertEqual(Q(r['direct']), Q(11, 20))
        self.assertEqual(Q(r['tree_min']), Q(9, 160))
        self.assertTrue(Q(r['left_excluded']) < Q('1.006') < Q('1.794') < Q(r['right_included']))

    def test_adverse_perturbations(self):
        for r in self.files['tolerance.csv']:
            v = [Q(q['k_mS_cm']) for q in self.files['focal.csv'] if q['recipe'] == r['recipe']]
            l, h = max(x for x in v if x < grouping.CUT), min(x for x in v if x >= grouping.CUT)
            e = Q(23, 100)
            self.assertTrue((1+e)*l < grouping.CUT < (1-e)*h)
            self.assertFalse(audit.near((1+e)*l, (1-e)*h))
        self.assertAlmostEqual(min(float(r['joint_limit']) for r in self.files['tolerance.csv']),
                               .2336093392115)


class PlanTests(unittest.TestCase):
    def test_pass_rule_when_b_has_no_events(self):
        self.assertEqual(trial.BLOCKS, planning.N)
        for wins in range(planning.N+1):
            self.assertEqual(trial.cold_rule(planning.N, wins, 0), wins >= planning.GOAL)
        self.assertEqual(trial.one_sided(8, 0), Q(1, 256))

    def test_joint_probability_against_brute_force(self):
        steps = [(1, 0), (0, 1), (1, 1), (0, 0), None]  # equally likely
        for n in (2, 3, 5):
            for needed in range(1, n+1):
                count = sum(None not in d and min(map(sum, zip(*d))) >= needed
                            for d in product(steps, repeat=n))
                self.assertEqual(planning.chance(.8, .4, .4, .2, n, needed), Q(count, 5**n))
        for r in [-.1, .41]:
            with self.assertRaises(ValueError):
                planning.chance(.8, .4, .4, r)

    def test_decimal_limits(self):
        self.assertEqual(planning.limits(.05, .35, .35),
                         planning.limits(Q(1,20), Q(7,20), Q(7,20)))
        self.assertEqual(planning.limits(1., 0., 0.)['upper'], 0)
        with self.assertRaises(ValueError):
            planning.limits(.9, .35, .35)

    def test_endpoint_limits(self):
        for a, c in [(35, 35), (70, 45), (10, 60)]:
            masses = [planning.chance(.95, Q(a,100), Q(c,100), Q(r, 100))
                      for r in range(max(0, a+c-95), min(a, c)+1, 5)]
            self.assertEqual(sorted(masses), masses)
        for same in (False, True):
            prior = trial.joint_plan(36, .35, .05, same)
            now = planning.limits(Q(1 if same else 2, 20), Q(7, 20), Q(7, 20))
            self.assertAlmostEqual(float(now['upper' if same else 'lower']),
                                   prior['chance_both_cold_zero_B'])
        b, a = planning.necessary()
        self.assertAlmostEqual((1-b)**36, .8)
        self.assertAlmostEqual(planning.tail(a), .8)


if __name__ == '__main__':
    unittest.main()
