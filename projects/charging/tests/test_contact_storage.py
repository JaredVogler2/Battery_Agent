"""C73–76. Exact polynomial checks and independent complex network arithmetic."""
from cmath import phase
import csv
from fractions import Fraction as Q
from math import degrees, prod
import os
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
import contact_storage as storage


def results(tag):
    with (storage.OUT/f'contact_storage_{tag}.csv').open() as source:
        return list(csv.DictReader(source))


def polynomial(coeff, x):
    value = 0
    for term in reversed(coeff):
        value = x*value + term
    return value


def independent_kernel(terms, cap, inverse, t, u):
    """Complete the resistance square directly, without polynomial products."""
    norm = bt = bu = curvature = Q(0)
    for f, enhanced, weight in terms:
        def point(v):
            d = (f*f+v*v)
            return 1+cap*f*f/d, cap*f*v/d
        x, y = point(t)
        a, b = point(u)
        z = f*inverse if enhanced else f
        norm += weight*(x*a+y*b)
        bt += weight*y*z
        bu += weight*b*z
        curvature += weight*z*z
    assert curvature < 0
    return norm-bt*bu/curvature


class StorageChecks(unittest.TestCase):
    def compare_kernel(self, terms, cap, inverse):
        coeff = storage.kernel(terms, cap, Q(20), inverse)
        freq = {f for f, _, _ in terms}
        n = 2*len(freq)+1
        self.assertEqual(len(coeff), n)
        self.assertEqual(coeff, [list(row) for row in zip(*coeff)])
        # More distinct points than either polynomial degree. The unspecified
        # positive integer used to clear fractions must be common to the grid.
        grid = [Q(i, n-i) for i in range(n)]
        scale = None
        for t in grid:
            for u in grid:
                actual = polynomial([polynomial(row, u) for row in coeff], t)
                den = prod((f*f+t*t)*(f*f+u*u) for f in freq)
                target = independent_kernel(terms, cap, inverse, t, u)*den
                self.assertLess(target, 0)
                if scale is None:
                    scale = actual/target
                    self.assertGreater(scale, 0)
                    self.assertEqual(scale.denominator, 1)
                self.assertEqual(actual, scale*target)
        return coeff

    def test_endpoints_and_curvature(self):
        terms = [(Q(1,2), False, Q(1)), (Q(1), False, Q(-4)),
                 (Q(2), True, Q(1)), (Q(1), True, Q(-1))]
        for inverse in (Q(0), Q(1,20)):
            coeff = self.compare_kernel(terms, Q(1,10), inverse)
            count, depth = storage.negative(coeff)
            self.assertGreater(count, 1)
            self.assertGreater(depth, 0)
        for bad in (terms[:-2], terms[2:]):
            with self.assertRaises(ValueError):
                storage.kernel(bad, Q(1,10), Q(20), Q(1,20))
        with self.assertRaises(ValueError):
            storage.kernel(terms, Q(1,10), Q(20), Q(1,10))

    def test_subdivision_and_sign(self):
        coeff = [-7, 16, -11, -4, 3, -18]
        left, right = storage.split(coeff)
        for x in map(Q, ('0', '.001', '1/3', '1', '2', '10')):
            self.assertEqual(polynomial(left, x),
                             (2+x)**5*polynomial(coeff, x/(2+x)))
            self.assertEqual(polynomial(right, x), polynomial(coeff, 1+2*x))
        # -100*((x-1)^2+(y-1)^2) - (1+x²)(1+y²). Perturb the
        # constant so that the same negative corners hide a zero or a peak.
        mat = [[-201, 200, -101], [200, 0, 0], [-101, 0, -1]]
        self.assertEqual(storage.negative(mat), (4, 1))
        with self.assertRaises(ArithmeticError):
            storage.negative(mat, max_depth=0)
        for constant in (-197, -196):
            mat[0][0] = constant
            with self.assertRaises(ArithmeticError):
                storage.negative(mat)
        mat[0][0], mat[-1][-1] = -201, 0
        with self.assertRaises(ArithmeticError):
            storage.negative(mat)

    def test_exact_band_and_contrast(self):
        # Three Pythagorean triangles give rational single-pole amplitudes.
        rows = [(Q(3,4), Q(4,5), Q(4,5)), (Q(4,3), Q(3,5), Q(3,5)),
                (Q(12,5), Q(5,13), Q(5,13))]
        gain = Q(5,4)
        err, _ = storage.check_fit(rows, Q(0), Q(1), Q(1), gain, gain, [])
        self.assertLess(err, 1e-14)
        for eps in (Q(0), Q(1,100)):
            terms = storage.coefficients(rows, eps, [2], [Q(2), Q(3)])
            contrast = sum(w*(1+f*f) for f, _, w in terms)
            if eps:
                self.assertGreater(contrast, 0)
            else:
                self.assertEqual(contrast, 0)
        # Difference below float resolution must still fail the exact check.
        with self.assertRaises(ValueError):
            storage.check_fit(rows, Q(0), Q(1), Q(1), gain+Q(1,10**45), gain, [])
        with self.assertRaises(ValueError):
            storage.check_fit(rows, Q(1), Q(1), Q(1), gain, gain, [(Q(1), Q(-1))])
        with self.assertRaises(ValueError):
            storage.coefficients(rows, Q(0), [2], [Q(-1), Q(3)])

    def test_saved_networks_and_window(self):
        fits = {r['allowance']:r for r in results('cost')}
        lags = results('lags')
        self.assertEqual(len(lags), 64)
        for e, cap, _, _, params, modes in storage.TRIALS:
            W = sum(Q(w) for _, w in modes)
            self.assertEqual(W, Q(fits[e]['W_feasible']))
            self.assertGreater(W, Q(cap))
            if e != '.03':
                self.assertLess(W-Q(cap), Q('0.0000002'))
            for row in (r for r in lags if r['allowance']==e):
                s = 1j*float(row['Hz'])
                common = 1/s + sum(float(w)/(s+float(t)) for t, w in modes)
                angles = [degrees(phase(s*(common+k*float(params[0])))) for k in (1, 20)]
                for key, ref in zip(('enhanced_deg','weak_deg','delta_deg'),
                                    angles+[angles[1]-angles[0]]):
                    self.assertAlmostEqual(float(row[key]), ref, delta=5.1e-9)
        for row in results('window'):
            k = float(row['extension'])
            w = float(fits[row['allowance']]['W_excluded'])
            e = float(row['relative_error'])
            # A rate at the common boundary attains both reactive extremes.
            def reactive(f):
                s = 1j*f
                return (s*(1/s+w/(1+s))).real
            ratio = reactive(k)/reactive(1/k)
            self.assertAlmostEqual(float(row['true_ratio_floor']), ratio, delta=5.1e-10)
            self.assertAlmostEqual(float(row['observed_ratio_floor']), ratio*(1-e)/(1+e),
                                   delta=5.1e-10)
        storage.verify(storage.window([]))

    @unittest.skipUnless(os.getenv('NIU_WORKBOOK'), 'optional source and proof replay')
    def test_raw_sign_certificates(self):
        rows = storage.contact(Path(os.environ['NIU_WORKBOOK']))
        storage.verify(storage.storage(rows))
        for eps, cap, indices, weights, *_ in storage.TRIALS:
            terms = storage.coefficients(rows, Q(eps), indices, list(map(Q, weights)))
            for inverse in (Q(0), Q(1,20)):
                self.compare_kernel(terms, Q(cap), inverse)


if __name__ == '__main__':
    unittest.main()
