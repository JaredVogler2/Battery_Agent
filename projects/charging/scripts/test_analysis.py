import unittest
import numpy as np
from run import crossing
from noise import expected


class Checks(unittest.TestCase):
    def test_recovery(self):
        row = np.array([1., .87, .88, .86, .85, 0])
        self.assertEqual(crossing(row, .88, 1), 2)
        self.assertEqual(crossing(row, .88, 2), 4)
        with self.assertRaises(ValueError):
            crossing(row, .88, 3)

    def test_noise(self):
        self.assertAlmostEqual(expected([-1, 0, 1], .5), .5)
        self.assertGreater(expected([1], .1), expected([1], 1))
