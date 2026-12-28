"""C79–80. Source-independent tests plus optional source replay and primal LP."""
import csv
from math import pi, sqrt
import os
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import contact_provenance as cp


def result(key):
    with (cp.RESULTS/f'contact_provenance_{key}.csv').open() as f:
        return list(csv.DictReader(f))


class SourceChecks(unittest.TestCase):
    def test_axes_and_ink(self):
        for plot in (cp.SI, cp.REPLY):
            for f, y in ((.01, 1.), (.1, .77), (.2, .345), (10., .01)):
                u, v = plot.xy(f, y)
                self.assertAlmostEqual(plot.hz(u), f)
                self.assertAlmostEqual(plot.level(v), y)
        with self.assertRaises(ValueError):
            cp.image(Path(__file__), cp.SI)

    def test_estimator(self):
        for g in (1., 2.5):
            data = [(f, cp.model(f, g, .0375)) for f in (.01,.05,.1,.15,1.,5.)]
            pars = cp.estimate(data)
            self.assertAlmostEqual(pars[0], g)
            self.assertAlmostEqual(pars[1], .0375)
            if g == 1.:
                self.assertAlmostEqual(cp.estimate(data, unit=True)[1], .0375)
            boxes = [(f, f, y-1e-6, y+1e-6) for f, y in data]
            lo, hi = cp.pole_bounds(boxes)
            self.assertLess(lo, 1/.0375**2)
            self.assertGreater(hi, 1/.0375**2)
            self.assertEqual(cp.pole_bounds(boxes, True) is None, g != 1.)
        self.assertIsNone(cp.pole_bounds([(1,1,1,1), (1,1,2,2)]))

    def test_equal_curve_construction(self):
        fx, fy = .08, .02
        for r in (4, 5, 20, 1000):
            rx = sqrt(((fx/fy)**2-1)/(r*r-1))/(2*pi*fx)
            for f in (.0001, .01, 1., 1000.):
                cap = cp.common_capacitance(f, fx, fy, r)
                for g, fc, res in [(2., fx, rx), (3., fy, r*rx)]:
                    v = g*cap/sqrt(1+(2*pi*f*res*cap)**2)
                    self.assertAlmostEqual(v, cp.model(f, g, fc))
        with self.assertRaises(ValueError):
            cp.common_capacitance(.01, fx, fy, 3.5)

    def test_summaries(self):
        arm = result('alignment')
        self.assertEqual(len(arm), 16)
        self.assertTrue(all(row['free_workbook_outside']=='0' for row in arm))
        self.assertLess(max(float(row['max_px']) for row in arm
                            if row['case']=='central' and row['source']=='S19'), .7)
        rho = float(result('fits')[0]['time_ratio'])
        for row in result('bounds'):
            self.assertLess(float(row['min_ratio']), rho)
            self.assertGreater(float(row['max_ratio']), rho)
            self.assertLess(float(row['max_ratio']), 7)
        stress = result('retention')
        self.assertEqual(stress[-1]['max_C1_over_C001_at_r_ge20'], 'unbounded')
        self.assertAlmostEqual(float(stress[1]['max_C1_over_C001_at_r_ge20']), .1629937)
        self.assertAlmostEqual(float(stress[1]['max_ratio_at_half_retention']), 9.8168328)


def primal(rows, eps, ratio, target):
    """Independent LP. Variables are 1/a, c, and v_i=p_i-c, with q_i/a=v_i+r²c."""
    from scipy.optimize import linprog
    scales = [max(row[j] for row in rows) for j in (1, 2)]
    n = len(rows)+2
    mat, rhs = [], []
    for i, (f, x, y) in enumerate(rows):
        for arm, value in enumerate((x, y)):
            for sign in (1, -1):
                bound = f*(value/scales[arm]-sign*eps)
                if bound <= 0:
                    continue
                line = [-sign if arm else 0., sign*bound**2*(ratio**2 if arm else 1.)]
                line += [0.]*len(rows)
                line[i+2] = sign*bound**2
                mat.append(line)
                rhs.append(0 if arm else sign)
    freq = [row[0] for row in rows]
    line = [0.]*n
    line[2+freq.index(1.)] = target**2
    line[2+freq.index(.01)] = -.01**2
    mat.append(line)
    rhs.append(0.)
    sol = linprog([0.]*n, A_ub=mat, b_ub=rhs, method='highs')
    if sol.status not in (0, 2):
        raise AssertionError(sol.message)
    return sol.success


@unittest.skipUnless(os.getenv('NIU_REVIEW'), 'optional workbook, supplement and review replay')
class RawChecks(unittest.TestCase):
    def test_replay_and_independent_checks(self):
        from scipy.optimize import curve_fit
        workbook, si, review = (Path(os.environ['NIU_'+key])
                                for key in ('WORKBOOK', 'SUPPLEMENT', 'REVIEW'))
        cp.run(workbook, si, review)
        rows = next(r for name, r, _ in cp.read_pairs(workbook) if name.startswith('S19'))
        for index in (1, 2):
            points = [(row[0], row[index]) for row in rows]
            f, v = zip(*points)
            fit, _ = curve_fit(lambda f, g, fc:g/(1+(f/fc)**2)**.5, f, v, p0=(1,.05))
            self.assertAlmostEqual(cp.estimate(points)[1], fit[1], places=6)
        for record in result('retention'):
            eps = float(record['peak_fraction'])
            r = float(record['max_ratio_at_half_retention'])
            for sign in (-1, 1):
                self.assertEqual(primal(rows, eps, r+sign*.001, .5), sign < 0)
                v = record['max_C1_over_C001_at_r_ge20']
                if v != 'unbounded':
                    self.assertEqual(primal(rows, eps, 20., float(v)+sign*.0001), sign < 0)


if __name__ == '__main__':
    unittest.main()
