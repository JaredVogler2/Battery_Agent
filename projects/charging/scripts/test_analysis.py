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


class ExactTest(unittest.TestCase):
    def test_pairs(self):
        from replicate import evaluate
        groups = np.array([0, 0, 1, 1, 2])
        files = np.array([0, 0, 0, 1, 1])
        y = np.array([2, 1, 3, 4, 5])
        result = evaluate(-y, y, groups, files)
        self.assertEqual(result, [2, 4, 2, 2, 1, 1, 1, 1, 1, .25])
        self.assertEqual(evaluate(y, y, groups, files)[-1], 1)
        tied = evaluate(np.ones(5), y, groups, files)
        self.assertEqual(tied[4], .5)
        self.assertEqual(tied[-1], 1)

    def test_shared_cells(self):
        from replicate import evaluate
        y = np.array([2, 3, 1])
        group = np.zeros(3)
        self.assertAlmostEqual(evaluate(-y, y, group, group)[-1], 1/6)
        y[0] = 3
        self.assertEqual(evaluate(-y, y, group, group)[3], 2)

    def test_file_restriction(self):
        from replicate import evaluate
        y = np.arange(3)
        self.assertEqual(evaluate(-y, y, np.zeros(3), y, stratify=True)[-1], 1)

    def test_power(self):
        from design import design, tail
        self.assertEqual(tail(3, 2, .5), .5)
        n, k, alpha, power = design(.65)
        self.assertEqual((n, k), (93, 55))
        self.assertLessEqual(alpha, .05)
        self.assertGreater(tail(n, k-1, .5), .05)
        self.assertGreaterEqual(power, .9)
