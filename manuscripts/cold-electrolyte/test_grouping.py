"""Independent checks by exhaustive set partitions on labelled observations."""
import csv
import io
import math
import os
import unittest
from fractions import Fraction
from functools import lru_cache
from pathlib import Path

import grouping

SOURCE = Path(os.environ.get('F21_CURVES', grouping.SOURCE))


@lru_cache(None)
def partitions(mask):
    """All partitions of the labelled leaves indicated by the bits in mask."""
    if not mask:
        return ((),)
    first = mask & -mask
    choices = []
    for blocks in partitions(mask ^ first):
        choices.append((first, *blocks))
        for i, block in enumerate(blocks):
            choices.append((*blocks[:i], first | block, *blocks[i+1:]))
    return tuple(choices)


def enumerate_bounds(values):
    """Solve every subproblem by labelled partitions, without sorting values.

    At any root partition each child can take its own extremal grouping.
    The bottom-up recursion therefore covers every tree, with no reliance
    on the singleton formula, the exchange argument or the geometric limit.
    """
    n = len(values)
    # A tree has at most n−1 nontrivial levels. This integer scaling makes
    # every child-count division exact and avoids repeated Fraction operations.
    scale = math.lcm(*(x.denominator for x in values)) * math.lcm(*range(1, n+1))**(n-1)
    leaves = [int(x*scale) for x in values]
    memo = {}
    for mask in range(1, 1 << n):
        k = mask.bit_count()
        direct = sum(x for i, x in enumerate(leaves) if mask & (1 << i)) // k
        if k == 1:
            memo[mask] = (direct,) * 7
            continue
        lo1 = hi1 = lo2 = hi2 = lo = hi = direct
        for p in partitions(mask):
            if len(p) == 1:  # identity grouping already covered
                continue
            children = [memo[m] for m in p]
            w = sum(child[0] for child in children) // len(p)
            lo1, hi1 = min(lo1, w), max(hi1, w)
            lo2 = min(lo2, sum(child[1] for child in children) // len(p))
            hi2 = max(hi2, sum(child[2] for child in children) // len(p))
            lo = min(lo, sum(child[5] for child in children) // len(p))
            hi = max(hi, sum(child[6] for child in children) // len(p))
        memo[mask] = direct, lo1, hi1, lo2, hi2, lo, hi
    return grouping.Bounds(*(Fraction(x, scale) for x in memo[(1 << n)-1]))


class GroupingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.readings = grouping.load(SOURCE)
        cls.csv = grouping.render(SOURCE)
        cls.rows = list(csv.DictReader(io.StringIO(cls.csv)))

    def test_labelled_partitions_and_nested_choices(self):
        self.assertEqual([len(partitions((1 << n)-1)) for n in range(1, 9)],
                         [1, 2, 5, 15, 52, 203, 877, 4140])
        count = 0
        for rid, block in self.readings.items():
            count += len(partitions((1 << len(block))-1))
            low = [Fraction(x[-20] < Fraction(5, 4)) for x in block]
            for label, scores in [('low', low), *((t, [v[t] for v in block]) for t in grouping.GRID)]:
                with self.subTest(recipe=rid, score=label):
                    self.assertEqual(grouping.bounds(scores), enumerate_bounds(scores))
        self.assertEqual(count, 13465)

    def test_sharp_low_interval(self):
        contrasts = []
        for _, a, _, b, _ in grouping.PAIRS:
            x, y = (grouping.bounds([int(v[-20] < Fraction(5, 4)) for v in self.readings[r]])
                    for r in (a, b))
            contrasts.append(x-y)
        self.assertEqual(grouping.equal_weight(contrasts), grouping.Bounds(
            Fraction(11, 20), Fraction(49, 300), Fraction(4, 5), Fraction(1, 12),
            Fraction(157, 180), Fraction(9, 160), Fraction(59, 64)))

    def test_csv(self):
        self.assertEqual(self.csv.encode('ascii'), (grouping.HERE / 'grouping.csv').read_bytes())
        self.assertEqual(len(self.rows), 176)
        aggregate = {(r['endpoint'], r['temperature_C']): r for r in self.rows
                     if r['scope'] == 'equal_salt'}
        self.assertEqual(len(aggregate), 11)
        row = aggregate['k_mS_cm', '-20']
        self.assertEqual((row['n_A'], row['n_B'], row['quantity']), ('36', '26', 'B_minus_A'))
        self.assertEqual([row[k] for k in ('direct', 'one_min', 'one_max', 'two_min',
                                           'two_max', 'tree_min', 'tree_max')],
                         ['0.712235992725', '0.172346927393', '1.093257646543',
                          '0.047974250983', '1.205652227538', '-0.000334040645', '1.282681401590'])
        self.assertEqual(aggregate['fraction_low', '-20']['quantity'], 'A_minus_B')
        # One particular pair can reverse even under a single unknown layer.
        pairs = [r for r in self.rows if r['scope'] == 'pair' and
                 r['endpoint'] == 'k_mS_cm' and r['temperature_C'] == '-20']
        self.assertEqual([r['recipe_B'] for r in pairs if Fraction(r['one_min']) < 0], ['Y060'])

    def test_boundary_inputs(self):
        for values in ([2], [0, 1], [1, 1, 1, 1], [-4, -1, 0, 0, 5, 8, 12]):
            expected = enumerate_bounds([Fraction(x) for x in values])
            self.assertEqual(grouping.bounds(reversed(values)), expected)
        self.assertEqual(grouping.bounds([False, True]).direct, Fraction(1, 2))
        self.assertEqual(grouping.bounds([1.25, '1.25']).direct, Fraction(5, 4))
        for values in ([], [0]*9, [math.nan], [math.inf], ['2/0'], [None]):
            with self.assertRaises(ValueError):
                grouping.bounds(values)
        with self.assertRaises(ValueError):
            grouping.equal_weight([])
        with self.assertRaisesRegex(ValueError, 'hash'):
            grouping.load(Path(__file__))


if __name__ == '__main__':
    unittest.main()
