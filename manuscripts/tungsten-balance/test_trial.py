"""Independent corner checks for the synthetic matched splits."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import unittest

import trial

EXAMPLE = Path(__file__).with_name('trial_example.csv')


class MatchedSplit(unittest.TestCase):
    def test_corners(self):
        y, q, e = trial.read(EXAMPLE)['synthetic_A']
        outcomes = [[], [], []]
        for left, right, a, b, c, d in product((-1, 1), repeat=6):
            recovery = F(950 + right, 1000 + left)
            outcomes[0].append(recovery)
            outcomes[1].append(recovery * (180 + b) - (160 + a))
            outcomes[2].append(recovery * (616 + 6*d) - (580 + 5*c))
        for values, observed in zip(outcomes, (y, q, e)):
            self.assertEqual((min(values), max(values)), observed)

    def test_synthetic_decisions(self):
        observed = [(trial.verdict(q), trial.verdict(e))
                    for _, q, e in trial.read(EXAMPLE).values()]
        self.assertEqual(observed, [('gain', 'inconclusive'), ('gain', 'gain'),
                                    ('loss', 'loss')])

    def test_zero_is_inconclusive(self):
        for bounds in [(0, 0), (0, 1), (-1, 0), (-1, 1)]:
            self.assertEqual(trial.verdict(bounds), 'inconclusive')

    def test_outward_rounding(self):
        self.assertEqual(trial.display((F(-1, 3), F(1, 3))), '[-0.3334, 0.3334]')

    def test_invalid_mass(self):
        for radius in ['-1', '1', '2']:
            with self.assertRaises(ValueError):
                trial.bounds({'after_g': '1', 'after_err_g': radius}, 'after', 'g')

    def test_invalid_capacity(self):
        with self.assertRaises(ValueError):
            trial.bounds({'before_mAh_g': '1', 'before_err_mAh_g': '2'}, 'before', 'mAh_g')


if __name__ == '__main__':
    unittest.main()
