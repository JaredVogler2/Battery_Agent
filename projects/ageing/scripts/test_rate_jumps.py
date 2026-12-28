"""A58 synthetic checks and offline audit of recorded visit selection."""
import unittest

from rate_jumps import jumps, selected
from voltage import table


class TemperatureSteps(unittest.TestCase):
    def test_first_tie_and_strict_cutoffs(self):
        # Two 3-degree steps, a 2-degree step and a 1-degree step.
        row = jumps([.4, 1, 1, 1], [25.1, 22.1, 25.1, 27.1, 26.1])
        self.assertEqual([row[k] for k in ('gt1', 'gt2', 'gt3')], [3, 2, 0])
        self.assertEqual(row['peak_end_index'], 1)
        self.assertEqual(row['peak_end_s'], .4)
        self.assertEqual(row['peak_delta_C'], -3.)
        self.assertEqual(row['up_gt2'], 1)
        self.assertEqual(row['reversals_gt2'], 1)

    def test_separated_reversals_and_elapsed(self):
        row = jumps([1, 1, .5, 1, .5, 1], [25, 28, 29, 32, 32, 28, 31])
        self.assertEqual(row['reversals_gt2'], 2)  # +,+,-,+
        self.assertEqual(row['gt3'], 1)
        self.assertEqual(row['peak_dt_s'], .5)
        self.assertEqual(row['peak_end_s'], 4.)
        self.assertEqual(row['peak_end_index'], 5)
        self.assertEqual(row['peak_delta_C'], -4.)
        self.assertEqual(jumps([1], [5, 5])['reversals_gt2'], 0)

    def test_invalid(self):
        for dt, t in [([], [26]), ([1], [26]), ([0], [26, 27]),
                      ([1], [26, float('nan')]), ([float('inf')], [25, 26])]:
            with self.assertRaises(ValueError):
                jumps(dt, t)

    def test_accepted_visits(self):
        rows = table('shared_jumps')
        expected = list(selected(table('rates_audit')))
        self.assertEqual(len(rows), len(expected))
        for z, (key, src) in zip(rows, expected):
            self.assertEqual({k:z[k] for k in key}, key)
            self.assertEqual(int(z['intervals']), int(src['samples'])-1)
            self.assertAlmostEqual(float(z['peak_to_C'])-float(z['peak_from_C']),
                                   float(z['peak_delta_C']))
            self.assertTrue(0 < float(z['peak_dt_s']) <= 2)
            self.assertTrue(0 <= int(z['gt3']) <= int(z['gt2']) <= int(z['gt1']))
        for cohort, n in [('primary', 282), ('first', 281)]:
            group = [z for z in rows if z['cohort'] == cohort]
            self.assertEqual(len(group), 3*n)
            self.assertEqual(len({(z['cell'], z['cycle']) for z in group}), n)
        primary = {(z['cell'], z['cycle']):int(z['gt2']) for z in rows
                   if z['cohort']=='primary' and z['rate']=='one' and int(z['gt2'])}
        self.assertEqual(primary, {('BOOST','1085'):318, ('CC','1123'):188,
                                   ('CC2','266'):105})


if __name__ == '__main__':
    unittest.main()
