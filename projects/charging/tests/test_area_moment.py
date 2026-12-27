"""Independent finite-population, boundary and sharpness checks for C36."""
import itertools
import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import area_moment as am
import quantiles as q


def uptake(x):
    # Independent untransformed sphere series at ell=1/4, x=1/d.
    return 1-6/math.pi**2*math.fsum(math.exp(-(n*math.pi*x/2)**2)/n**2
                                    for n in range(1, 300))


class AreaTests(unittest.TestCase):
    ds = (6.28, 11.35, 19.34)

    def test_discrete_population_enumeration(self):
        # Enumerate inverse diameters in units 1/16, eight equal volume
        # portions. These moments admit both relaxed extrema on the mesh.
        moments = {11/32: [], 13/32: [], 15/32: []}
        bins = [(8, 16, 2), (4, 8, 4), (2, 4, 2)]
        choices = [list(itertools.combinations_with_replacement(range(a, b+1), n))
                   for a, b, n in bins]
        u = {k: uptake(k/16) for k in range(2, 17)}
        for parts in itertools.product(*choices):
            xs = sum(parts, ())
            mu = sum(xs)/128
            if mu in moments:
                moments[mu].append(math.fsum(u[k] for k in xs)/8)
        for mu, values in moments.items():
            lo, hi = am.bounds((2, 4), .25, 1/mu, (.25, .75), 1, 8)
            self.assertAlmostEqual(min(values), lo, places=13)
            self.assertAlmostEqual(max(values), hi, places=13)

    def test_extremal_atoms(self):
        # Two equal-probability bins. Median 2, mu=.75. The relaxed
        # maximizer has inverse diameters 1 and .5, median diameter 1.
        lo, hi = am.bounds((2,), .25, 4/3, (.5,))
        self.assertAlmostEqual(lo, .5*uptake(.5))
        self.assertAlmostEqual(hi, .5*(uptake(1)+uptake(.5)))
        for e in (.01, 1e-4, 1e-7):
            atoms = [(e, .5+(.5-.5*e)/e), (.5-e, .5), (.5, e)]
            for weight, target in ((1., lo), (e, hi)):
                law = [(p*weight, x) for p, x in atoms]
                law += [(.5*(1-weight), 1), (.5*(1-weight), .5)]
                self.assertLess(sum(p for p, x in law if x > .5), .5)
                self.assertGreaterEqual(sum(p for p, x in law if x >= .5), .5-1e-14)
                self.assertAlmostEqual(sum(p*x for p, x in law), .75)
                value = sum(p*q.response(x/2)[0] for p, x in law)
                self.assertLess(abs(value-target), 2*e)

    def test_support_and_ties(self):
        self.assertEqual(am.bounds((), 1., 10., ()), (0., q.response(.2)[0]))
        for value in am.bounds((4, 4), 1., 4., (.2, .8), 4, 4):
            self.assertAlmostEqual(value, q.response(.5)[0])
        # Endpoints with support [1,8], median 2. Only min mean is attained.
        a, b = am.bounds((2,), .25, 3.2, (.5,), 1, 8)
        self.assertAlmostEqual(a, b)
        for d32 in (0., 4/3, 1., 3.3):
            with self.assertRaises(ValueError):
                am.bounds((2,), .25, d32, (.5,), 1, 8)
        for ds, ps in [((2,), (.5,)), ((2, 1), (.1, .5)), ((1, 2), (.3, .3))]:
            with self.assertRaises(ValueError):
                am.bounds(ds, 1., 4., ps)

    def test_uncertainty(self):
        a, b = self.ds, tuple(d+.2 for d in self.ds)
        lo, hi = am.interval_bounds(a, b, 1., 9.5, 10.5)
        for ds in itertools.product(*zip(a, b)):
            for d32 in (9.5, 10., 10.5):
                low, high = am.bounds(ds, 1., d32)
                self.assertGreaterEqual(low, lo-1e-14)
                self.assertLessEqual(high, hi+1e-14)
        # Overlapping intervals admit one atom at the mean inverse diameter.
        _, hi = am.interval_bounds((4, 3), (8, 7), 1., 5., 6., (.2, .8))
        self.assertAlmostEqual(hi, q.response(.4)[0])
        with self.assertRaises(ValueError):
            am.interval_bounds((7, 3), (8, 6), 1., 5., 6., (.2, .8))

    def test_grid(self):
        for name, rows in am.results().items():
            self.assertEqual((q.BASE/"results"/name).read_bytes(), q.encode(rows))
        self.assertAlmostEqual(am.crossover(self.ds, 1.), 9.28639174762, places=9)
        for _, ds in q.read_table(q.TABLE.read_bytes()):
            for length in q.LENGTHS:
                old = q.one(0, ds, length)
                cross = am.crossover(ds, length)
                lo, hi = am.bounds(ds, length, cross)
                self.assertAlmostEqual(hi/lo, old["next_floor_factor"], places=12)
                self.assertAlmostEqual(lo, old["uptake_lo"])
                self.assertLessEqual(hi, q.response(2*length/cross)[0]+1e-14)


if __name__ == "__main__":
    unittest.main()
