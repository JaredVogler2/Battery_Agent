"""Offline regression and independent small-instance checks for F21."""
from fractions import Fraction
from hashlib import sha256
from itertools import permutations, product
from math import exp
from statistics import mean, median
from types import SimpleNamespace
import unittest

import equilibrium as eq
import pairing as pair
import study
import trial
from extract import GRID, HERE, pack, primary


class TestData(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        src = study.load()
        cls.y, cls.r = src['Y'], src['R']
        cls.main = [v for v in cls.y if v.normal]
        cls.arms = study.recipes(cls.y)
        cls.orig = [v for s in study.SALTS for v in cls.arms[s, 0]]
        cls.pc = [v for s in study.SALTS for v in cls.arms[s, 7]]
        cls.tables = study.results() | pair.results() | eq.results() | trial.results()

    def test_pinned_tables(self):
        study.verify(self.tables)
        self.assertEqual(sha256((HERE/'data/sodium_scope.csv').read_bytes()).hexdigest(),
                         '0207a63985d539128a7a7937dab34a948eaf707a290801edd5ecbbacb34e3618')
        self.assertEqual((len(self.y), len(self.r)), (1085, 504))
        self.assertEqual([sum(len(t.k) for t in src) for src in (self.y, self.r)], [10938, 5035])
        self.assertEqual(len(study.groups(self.y)), 210)
        self.assertEqual(len(study.groups(self.y, lambda v: v.mmol)), 211)
        self.assertEqual(sum(x <= 0 for t in self.y for x in t.k.values()), 41)
        self.assertEqual([v.first for v in self.y if abs(v.molal-v.reported) > 1e-6], [4532, 4542])
        self.assertEqual(len(self.main), 497)
        self.assertEqual(len(study.groups(self.main)), 78)

    def test_integrity_errors(self):
        with self.assertRaises(ValueError):
            list(pack('Y', [(2, '', -30, ('1',)*5, ('2',)*5, '1e-3')]))
        with self.assertRaises(ValueError):
            list(primary(b'inverse temperature\n3.142\n'))
        with self.assertRaises(ValueError):
            list(pack('R', [(i, 'collision', t, (str(t),)*5, ('',)*5, '1e-3')
                            for i, t in enumerate(GRID, 1)]))
        for vals, n in [([0, 2], 0), ([1, 2, 3], 1)]:
            with self.assertRaises(ValueError):
                study.maxgap(vals, n)

    def test_counts_and_salt_pairs(self):
        self.assertEqual((len(self.orig), len(self.pc)), (36, 26))
        self.assertEqual(sum(v.low for v in self.orig), 21)
        self.assertEqual(sum(v.low for v in self.pc), 1)
        self.assertEqual(sum(v.low for v in self.orig if v.monotone), 20)
        self.assertEqual(sum(v.monotone for v in self.orig), 35)
        self.assertLess(max(v.k[-20] for v in self.orig+self.pc if v.low), 1.006)
        self.assertGreater(min(v.k[-20] for v in self.orig+self.pc if not v.low), 1.794)
        self.assertLess(min(v.k[-20] for v in self.pc), min(v.k[-20] for v in self.orig))
        self.assertLess(max(v.first for v in self.orig), min(v.first for v in self.pc))
        for s in study.SALTS:
            a, b = self.arms[s, 0], self.arms[s, 7]
            self.assertGreater(mean(c.k[-20] for c in b), mean(c.k[-20] for c in a))
            self.assertLess(abs(a[0].molal-b[0].molal), .011)
            for p in (0, 35, 63, 70):
                self.assertGreater(median(c.k[-20] for c in b),
                                   median(c.k[-20] for c in self.arms[s, p]))
            self.assertGreater(study.metrics(a)['cv_20'], study.metrics(b)['cv_20'])
            self.assertGreater(study.metrics(a)['cv_60'], study.metrics(b)['cv_60'])
        avg = self.tables['contrasts'][-1]
        self.assertAlmostEqual(avg['difference'], .712235993)
        self.assertAlmostEqual(avg['original_low']-avg['substituted_low'], .55)
        self.assertAlmostEqual(avg['upper_change'], -.0245060803)
        self.assertGreater(min(z['worst_delete_one_difference'] for z in self.tables['contrasts']), .372)

    def test_unrestricted_loadings(self):
        rows = self.tables['absolute_gaps']
        self.assertEqual(len(rows), 3190)
        self.assertEqual(sum(r['nonpositive'] for r in rows), 41)
        by_name = study.groups(self.y+self.r)
        primary = {c.recipe for c in self.orig}
        for t in (-30, -20, -10):
            case = [r for r in rows if r['temperature_C'] == t and r['n'] >= 4]
            self.assertEqual(len(case), 239 if t == -30 else 240)
            self.assertEqual(sum(r['recipe'][0] == 'Y' for r in case), 160)
            for r in case:
                measured = sorted(q.k[t] for q in by_name[r['recipe']] if t in q.k)[1:-1]
                self.assertAlmostEqual(r['gap_mS_cm'], max(b-a for a, b in zip(measured, measured[1:])))
            self.assertEqual({r['recipe'] for r in case if r['recipe'][0] == 'Y'
                              and r['archive_rank'] <= 5}, primary)
            self.assertEqual({r['recipe'] for r in case if r['pooled_rank'] <= (5 if t == -30 else 6)},
                             primary if t == -30 else primary | {'R065'})
        self.assertTrue(all(q.k[-30] < 0 for q in by_name['Y207']))

    def test_substitution_elsewhere(self):
        sets = study.groups(self.tables['backgrounds'], lambda r: r['EMC_wt_pct'])
        for emc, a, b, n0, n1, gain in [(30, 36, 26, 21, 1, .712235993),
                                         (50, 27, 27, 0, 0, .009036527),
                                         (70, 45, 50, 0, 0, .002285430)]:
            group = sets[emc]
            self.assertEqual(tuple(r['FSI_mol_pct'] for r in group), study.SALTS)
            self.assertEqual([sum(r[key] for r in group) for key in
                              ('n_original', 'n_new', 'n_low_original', 'n_low_new')], [a,b,n0,n1])
            self.assertAlmostEqual(mean(r['mean_difference'] for r in group), gain)
            for r in group:
                self.assertEqual(10*r['PC_new_wt_pct']+emc, 100)

    def test_marginal_separation_and_normalization(self):
        control = set(study.groups(self.orig))
        for t in (-30, -20, -10):
            ranking = study.ranked(self.main, t)
            self.assertEqual(len(ranking), 74)
            self.assertEqual({r for _, r, *_ in ranking[:5]}, control)
            self.assertGreater(ranking[4][0], ranking[5][0])
        self.assertEqual({r['recipe'] for r in self.tables['replicates'] if r['gap_at_least_two']}, control)
        self.assertAlmostEqual(self.tables['normalization'][1]['guaranteed_error_limit'], .023975095)
        raw = study.ranked(self.main, -20, 0)
        self.assertEqual(raw[0][1], 'Y060')
        self.assertGreater(raw[0][0], 3.42)
        margins = [r for r in self.tables['margins'] if r['temperature_C'] == -20
                   and r['trim'] == 1 and r['scale'] == 'raw']
        self.assertAlmostEqual(margins[0]['rank_separator_relative_error'], .0871576791)

    def test_fits_and_challenges(self):
        originals = set(study.groups(self.orig))
        rows = [row for row in self.tables['fits'] if row['recipe'] in originals]
        self.assertEqual(sorted(row['rank'] for row in rows), [1, 2, 3, 6, 8])
        self.assertTrue(all(row['between_groups'] for row in rows))
        self.assertEqual(sum(r['rank'] == '' for r in self.tables['fits']), 1)
        for src, counts in ((self.main, (22, 0, 0)), ([v for v in self.r if v.normal], (0, 12, 0))):
            self.assertEqual((sum(v.flag and v.low for v in src), sum(v.flag and not v.low for v in src),
                              sum(not v.flag and v.low for v in src)), counts)
        self.assertEqual(sum(v.flag and v.normal and v.monotone for v in self.r), 3)
        self.assertEqual([r['errors_max'] for r in self.tables['pairings'] if r['recipe']=='all'],
                         [0, 31, 19])
        self.assertEqual(sum(r['jointly_low_min'] for r in self.tables['persistence']), 8)
        self.assertEqual(sum(r['jointly_low_rising'] for r in self.tables['persistence']), 21)


class TestCalculations(unittest.TestCase):
    def test_path_counts(self):
        cs = [[2, 3, 4], [3, 1], [4, 4, 1], [8, 2]]
        nums = list(product(*cs))
        desc = sum(any(x > y for x, y in zip(row, row[1:])) for row in nums)
        self.assertEqual(pair.inversion_counts(cs), (desc, len(nums)))
        for e in range(3):
            b = [1000/(x+273.15) for x in GRID]
            for t in GRID:
                self.assertAlmostEqual(sum(w*x**e for w, x in zip(pair.projection(t), b)),
                                       (1000/(t+273.15))**e)

    def test_exhaustive_correspondence(self):
        cols = ((.7, 1, 2.1), (1.1, 1.9, 2.5), (1.6, 2.3, 3), (2.5, 3.2, 3.4), (3.5, 4.4, 6))
        z = [SimpleNamespace(k=dict(zip((-20, -10, 0, 10, 20), tr)), low=tr[0]<1.25)
             for tr in zip(*cols)]
        for rise in (True, False):
            possible = set()
            for rest in product(*(list(permutations(q)) for q in cols[1:])):
                paths = list(zip(cols[0], *rest))
                if rise and any(sorted(row) != list(row) for row in paths):
                    continue
                flags = {i for i, row in enumerate(paths) if row[2]/row[4] < .52}
                lows = {0, 1}
                possible.add((len(flags & lows), len(flags-lows), len(flags ^ lows)))
            self.assertEqual(possible, pair.choices(z, rise))

    def test_equilibrium(self):
        self.assertAlmostEqual(eq.liquidus(1, 0), 38.1)
        for temp in (-30, -20, -10, 0):
            for m in (.85, .9, .95):
                w = eq.crossing(temp, m)
                self.assertAlmostEqual(eq.activity(w, m), eq.equilibrium_activity(temp))
        self.assertAlmostEqual(eq.crossing(-20, .9), .333817136)
        # Rebuild from the two binary activities and the three-component factor.
        e, u, m = .63/.088062, .37/.104105, .9
        x = u/(u+e)
        binary1 = (1-x)*exp(-.66992*x*x+4.284*x**3-2.5671*x**4)
        binary2 = exp(.042895*m**1.5-.38832*m*m+.0663*m**2.5-.017291*m**3)/(1+.176124*m)
        expected = e/(u+e+2*m)*binary1/(1-x)*binary2*(1+.176124*m)
        expected *= exp(x*x*m**1.5*(2.7936-7.8747*x+1.7636*m**.5))
        self.assertAlmostEqual(eq.activity(.63, .9), expected)
        for args in [(.5, .96), (-.2, .5), (0, 1)]:
            with self.assertRaises(ValueError):
                eq.liquidus(*args)

    def test_absolute_failure_guard(self):
        rows = trial.results()
        plan = rows['joint']
        for entry, prob in zip(plan[:2], (.800543933, .630808746)):
            self.assertAlmostEqual(entry['chance_both_cold'], prob)
            self.assertLessEqual(entry['chance_both_cold_zero_B'], entry['chance_zero_B'])
            self.assertAlmostEqual(entry['chance_zero_B'], (1-entry['p_low_B'])**36)
        self.assertEqual(trial.upper95(36, 36), 1)
        self.assertGreater(trial.upper95(1, 36), .10)
        for n in (8, 36):
            sample = [dict(r, preparation_id=f"s{i}", qc_ok='1', k20=8, k60=16,
                           k_minus20_24h=2 if r['arm']=='B' and int(r['block'])<=n else 1)
                      for i, r in enumerate(rows['pilot_template'])]
            scored = trial.score(sample)
            self.assertTrue(all(scored[k]['qualifies'] for k in ('A', 'C')))
            self.assertEqual(scored['B']['low'], 36-n)
            self.assertEqual(trial.passes(scored), n == 36)
        self.assertAlmostEqual(scored['B']['upper95'], .07984650952)
        edge = [dict(r, k_minus20_24h='1.25' if r['arm'] == 'B' else '1',
                     k20='6.004' if r['arm'] == 'B' else '6.32') for r in sample]
        self.assertTrue(trial.passes(trial.score(edge)))
        next(r for r in edge if r['arm'] == 'B')['k_minus20_24h'] = '1.2499999'
        self.assertFalse(trial.passes(trial.score(edge)))

    def test_proposed_decision(self):
        self.assertEqual(trial.one_sided(0, 0), 1)
        self.assertEqual(trial.one_sided(5, 1), Fraction(7, 64))
        self.assertEqual(trial.one_sided(6, 0), Fraction(1, 64))
        self.assertFalse(trial.cold_rule(36, 7, 0))
        self.assertTrue(trial.cold_rule(36, 8, 0))
        self.assertAlmostEqual(trial.planning(36, .35, .05), .800543933)
        empty = trial.results()['pilot_template']
        with self.assertRaises(ValueError):
            trial.score(empty)
        synthetic = [dict(r, preparation_id=f"mock_{i}", qc_ok='1', k20=8, k60=16,
                          k_minus20_24h=1 if r['arm']=='A' else 2) for i, r in enumerate(empty)]
        got = trial.score(synthetic)
        self.assertTrue(got['A']['qualifies'])
        self.assertFalse(got['C']['qualifies'])
        for changes in (dict(preparation_id='mock_2'), dict(qc_ok='0'), dict(k20='nan')):
            with self.assertRaises(ValueError):
                trial.score([dict(synthetic[0], **changes), *synthetic[1:]])


if __name__ == '__main__':
    unittest.main()
