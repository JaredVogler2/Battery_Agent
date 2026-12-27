"""C35 independent series, extremal populations and quantile-design checks."""
import csv
import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import quantiles as q


class QuantileTests(unittest.TestCase):
    labs = q.read_table(q.TABLE.read_bytes())

    def test_source_and_csv(self):
        self.assertEqual(len(self.labs), 7)
        self.assertEqual(self.labs[3], (4, (6.28, 11.35, 19.34)))
        for name, rows in q.results(self.labs).items():
            path = q.BASE / "results" / name
            self.assertEqual(path.read_bytes(), q.encode(rows))
            with path.open() as fp:
                self.assertEqual(len(list(csv.DictReader(fp))), len(rows))
        with self.assertRaises(ValueError):
            q.read_table(q.TABLE.read_bytes().replace(b'5.81', b'5.80'))
        with self.assertRaises(ValueError):
            q.volume_bounds((6, 6, 20), 1)

    def test_response(self):
        # Long direct series independent of the small-x transformation.
        for x in [.001, .01, .1, .14999, .15, .15001, .25, .75, 1.9, 3.1]:
            modes = [math.exp(-math.pi**2*x*x*n*n) for n in range(1, 4001)]
            u = 1 - (6/math.pi**2)*math.fsum(
                val/(n*n) for n, val in enumerate(modes, 1))
            h = u - 4*x*x*math.fsum(modes)
            for actual, ref in zip(q.response(x), (u, h)):
                self.assertAlmostEqual(actual, ref, delta=3e-15)
        self.assertEqual(q.response(0), (0., 0.))
        self.assertEqual(q.response(math.inf), (1., 1.))
        self.assertAlmostEqual(q.response(1e-14)[0]/1e-14, 6/math.sqrt(math.pi), places=12)

    def test_extreme_volume_populations(self):
        # For upper uptake add tiny masses at the right edges to keep exact
        # left quantiles. For lower uptake put the last 10% at a large finite size.
        for _, ds in self.labs:
            for ell in q.LENGTHS:
                a, b, f50, parts = q.volume_bounds(ds, ell)
                f = lambda d: q.response(2*ell/d)[0]
                u = list(map(f, ds))
                self.assertAlmostEqual(b-a, .1+.3*(u[0]-u[2]))
                small = 1e-11
                high = math.fsum((m-small)*f(x) + small*f(y) for x, y, m in
                                 zip((small, *ds), (*ds, ds[-1]), q.MASSES))
                low = math.fsum(m*f(d) for m, d in zip(q.MASSES, (*ds, 1e13)))
                self.assertTrue(a-1e-14 <= low <= a+1e-11)
                self.assertTrue(b-1e-11 <= high <= b+1e-14)
                if ell <= 2:
                    self.assertTrue(a < f50 < b)
                if ell == 3:
                    self.assertEqual(b < f50, ds[-1] != 19.57)
                if ell >= 3.016:
                    self.assertLess(b, f50)
                self.assertAlmostEqual(sum(parts), b-a)

    def test_number_bound(self):
        for _, ds in self.labs:
            d10, d50, d90 = ds
            self.assertGreater(.1*(d90/d50)**2*(d90/d50-1), 2/27)
            threshold = math.sqrt(math.log(6)/(1/d50**2-1/d90**2))/(2*math.pi)
            self.assertLess(threshold, 3.016)
            for ell in q.LENGTHS:
                bound, c = q.number_max(ds, ell)
                self.assertLess(bound, q.response(2*ell/d50)[0])
                # Independent pointwise comparison on a mesh in each bin.
                # For a fractional objective the sum of the maxima must be zero.
                def objective(d):
                    return d**3 * (q.response(2*ell/d)[0] - bound)
                total = 0.
                for left, right, mass in zip((0., *ds), (*ds, 5*d90), q.MASSES):
                    val = objective(min(max(c, left), right))
                    for k in range(1, 101):
                        self.assertLessEqual(objective(left+(right-left)*k/100), val+1e-9)
                    total += mass*val
                self.assertAlmostEqual(total, 0., delta=1e-9)

    def test_percentile_minimax(self):
        for _, ds in self.labs:
            for ell in q.LENGTHS:
                a, b, _, parts = q.volume_bounds(ds, ell)
                i, p, target = q.next_quantile(a, b, parts)
                share = (p-q.P_LEFT[i])/q.MASSES[i]
                for k in range(21):
                    t = k/20
                    factor = (b-(1-share)*(1-t)*parts[i])/(a+share*t*parts[i])
                    self.assertAlmostEqual(factor, target, delta=5e-14)
                for width in parts:
                    for k in range(101):
                        frac = k/100
                        factor = max((b-(1-frac)*width)/a, b/(a+frac*width))
                        self.assertGreaterEqual(factor+1e-13, target)


if __name__ == "__main__":
    unittest.main()
