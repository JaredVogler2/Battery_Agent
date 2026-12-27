import unittest
from compare import crossover, match
from extract import step


class Tests(unittest.TestCase):
    def test_interpolation(self):
        self.assertEqual(match([(5,8,4),(1,4,2)], 2), [5,2.5])
        with self.assertRaises(ValueError):
            match([(3,1),(4,2)], 2)

    def test_identical(self):
        ref = dict(usable=.9, efficiency=.96)
        self.assertAlmostEqual(crossover(ref,ref,3000,.05,1),100)
        self.assertAlmostEqual(crossover(ref,ref,3000,.05,.75),75)

    def test_energy(self):
        ref = dict(usable=1, efficiency=1)
        other = dict(usable=.8, efficiency=.8)
        self.assertAlmostEqual(crossover(ref,other,1000,.1,1),60)

    def test_integration(self):
        row = [0]*18
        row[3], row[6], row[7], row[12], row[15] = 2, 3, -1, -2, -6
        self.assertEqual(step([row]), (2,-6,-2,0,0))

    def test_prefix(self):
        from boundary import prefix_energy
        curve = [(0,0),(.1,.2),(.3,.8)]
        self.assertAlmostEqual(prefix_energy(curve,.2),.5)
        self.assertIsNone(prefix_energy(curve,-.01))
        with self.assertRaises(ValueError):
            prefix_energy(curve,.4)

    def test_boundary(self):
        from boundary import calculate
        result = calculate((4,3,1.2,1),(3.5,3,1,1),[(0,0),(.2,.5)])
        self.assertGreater(result['gain_pp'],0)
        self.assertEqual(result['shared_input_gap_pp'],0)
        self.assertAlmostEqual(result['trimmed_gap_pp'],0)
