"""C65–66. Synthetic certificates, independent LPs, optional Niu source checks."""
import csv
from fractions import Fraction as Q
import json
from math import exp, log, pi, prod, sqrt
import os
from pathlib import Path
import sys
import unittest

import numpy as np
from scipy.integrate import quad
from scipy.optimize import linprog

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import optical_relaxation as rel
import optical_phase as phase


def rows(name):
    with (rel.OUT / ("optical_"+name+".csv")).open() as f:
        return list(csv.DictReader(f))


def single_lp(x, y):
    """Minimize T with 1 <= y_i (a + b x_i) <= T for nonnegative a,b."""
    x, y = np.array(x, float), np.array(y, float)
    m = np.column_stack((y, x*y))
    n = len(m)
    res = linprog([0, 0, 1], np.r_[np.c_[m, -np.ones(n)], np.c_[-m, np.zeros(n)]],
                  np.r_[np.zeros(n), -np.ones(n)])
    if not res.success:
        raise ValueError(res.message)
    return res.fun


def box_lp(x, a, e):
    """Fit a nonnegative affine reciprocal square without triple tests."""
    lhs, rhs = [], []
    for xi, v in zip(x, a, strict=True):
        lhs.append([-1., -float(xi)])
        rhs.append(-float(1/(v+e)**2))
        if v > e:
            lhs.append([1., float(xi)])
            rhs.append(float(1/(v-e)**2))
    return linprog([0, 0], lhs, rhs).success


def complex_response(bands, f):
    """Expand products into simple poles explicitly, testing strict properness."""
    if bands[-1][1] is not None:
        raise ValueError("feedthrough")
    poles = np.asarray([lo for lo, _ in bands])
    zeros = np.asarray([hi for _, hi in bands[:-1]])
    weights = np.asarray([prod(zeros-p)/prod(np.delete(poles, i)-p)
                          for i, p in enumerate(poles)])
    if min(weights) <= 0 or min(poles) <= 0:
        raise ValueError("invalid rate or weight")
    return sum(w/(p+1j*f) for w, p in zip(weights, poles, strict=True))


def quadrature_lower(tr, f, a, lag):
    """Numerical lower check only. Integrate in log rate without root isolation."""
    p, q = np.zeros(len(f)), np.zeros(len(f))
    for vector, weights in ((p, tr["p"]), (q, tr["q"])):
        for i, w in weights.items():
            vector[int(i)] = w

    def positive(x):
        t = exp(x)
        return max(0., t*sum((p*f + q*t)/(t*t + f*f)))

    support = sum(quad(positive, j, j+1, epsabs=5e-13, epsrel=1e-12)[0]
                  for j in range(-40, 35))
    value = p@np.radians(lag) + q@np.log(a) - abs(q).sum()*log(tr["K"])
    return np.degrees((value-support)/abs(p).sum())


class AmplitudeChecks(unittest.TestCase):
    def test_power_rounding(self):
        r = Q("1.0000123")**4
        self.assertEqual(rel.power_bound(r), rel.power_bound(r, True))
        for z in (r-Q(1,10**40), r+Q(1,10**40), Q(3)):
            lo, hi = (Q(rel.power_bound(z, upper)) for upper in (False, True))
            self.assertLess(lo**4, z)
            self.assertLess(z, hi**4)
            self.assertEqual(hi-lo, Q(1,10**7))
        with self.assertRaises(ValueError):
            rel.power_bound(Q(1,2))

    def test_complex_square_to_positive_poles(self):
        r, w = np.array([.03, .7, 14.]), np.array([.15, 2., 7.])
        f = np.geomspace(.001, 100., 50)
        g = sum(c/(v+1j*f) for c, v in zip(w,r))
        # Cross terms distribute over both squared poles.
        a = [2*c*sum(w*v/(v+r)) for c,v in zip(w,r)]
        self.assertGreater(min(a), 0)
        square = sum(c/(v*v+f*f) for c,v in zip(a,r))
        np.testing.assert_allclose(abs(g)**2, square, rtol=1e-13)

    def test_endpoint_and_single_laws(self):
        x = list(map(Q, [1,4,9,16,25]))
        for y in ([Q(1)]*5, [1/u for u in x], [3/(u+7) for u in x]):
            self.assertEqual(rel.one_pole(x,y)[:3], (1,1,1))
        self.assertEqual(rel.one_pole(x[:2], [Q(1), Q(4)])[2], 4)
        self.assertEqual(rel.one_pole(x[:2], [Q(1), Q(1,16)])[2], 4)

    def test_known_alternating_certificate(self):
        # Choose exact positive squared-pole sum m, y=m/T on positive dual
        # entries, y=m on negative ones. Complementary slackness fixes T.
        target = Q(103,100)**4
        for first, last in ((0,0), (1,0), (0,1), (1,1)):
            roots = [Q(2), Q(13)]
            x = [Q(i*i) for i in range(1, 6+first+last)]
            m = [1/(u+2)+3/(u+13)+first/u+last for u in x]
            y = [v/target if i%2 == first else v for i,v in enumerate(m)]
            self.assertEqual(rel.dual(x,y,roots,first), target)
            for v, exact in zip(sorted(rel.poles(x,y,first,last)), roots, strict=True):
                self.assertAlmostEqual(float(v), float(exact), places=8)
        with self.assertRaises(ArithmeticError):
            rel.dual(x[:3], y[:3], roots, 0)

    def test_nontrivial_mixture_solve(self):
        target = Q(103,100)**4
        x = [Q(i*i) for i in range(1,6)]
        y = [(1/(u+2)+3/(u+13))/(1 if i%2 else target) for i,u in enumerate(x)]
        data = [(Q(i+1),Q(str(sqrt(z)))) for i,z in enumerate(y)]
        pair,triple,one,lo,hi,_,pattern = rel.solve(data)
        self.assertEqual(pattern, "+-+-+")
        self.assertLess(pair,triple)
        self.assertLess(triple,lo)
        self.assertLess(hi,one)
        self.assertLessEqual(lo,hi)
        for v in (lo,hi):
            self.assertAlmostEqual(float(v),float(target),places=11)

    def test_random_interval_and_ratio_lps(self):
        rng = np.random.default_rng(65)
        hits = set()
        for n in (3,4,7):
            for _ in range(12):
                x = [Q(int(i)) for i in sorted(rng.choice(range(1,100),n,replace=False))]
                a = [Q(int(i),100) for i in rng.integers(1,101,n)]
                y = [v*v for v in a]
                self.assertAlmostEqual(single_lp(x,y)**.25,
                                       float(rel.one_pole(x,y)[2])**.25, places=8)
                for e in (Q(0), min(a), Q(1,4), Q(1,2)):
                    shape, line = rel.box_checks(x,a,e)
                    hits.add(line)
                    self.assertEqual(line,box_lp(x,a,e))
                    self.assertFalse(line and not shape)
        self.assertEqual(hits, {True,False})

    def test_additive_bracket(self):
        # At two frequencies, an increasing amplitude forces at least
        # half the peak-normalized difference, attainable by constant gain.
        result = rel.floor_trial([(Q(1), Q(1)), (Q(2), Q(4))])
        for lower, upper in (("one_low","one_high"), ("mixture_floor","shape_pass")):
            self.assertLess(Q(result[lower]), Q(3,8))
            self.assertEqual(Q(result[upper]), Q(3,8))

    def test_aggregate_certificates(self):
        amp = rows("relaxation_amplitudes")
        self.assertEqual(len(amp), 28)
        for row in amp:
            chain = [Q(row[k]) for k in ("pair_floor","triple_floor","mix_low","one_low")]
            self.assertEqual(chain,sorted(chain))
            for key in ("mix","one"):
                width = Q(row[key+"_high"])-Q(row[key+"_low"])
                self.assertTrue(0 <= width <= Q(2,10**7))
        drops = rows("relaxation_deletions")
        self.assertEqual(sum(int(r["deletions"]) for r in drops),110)
        for r in drops:
            self.assertEqual(int(r["no_gain"])+int(r["strict_gain"]),int(r["deletions"]))


class PhaseChecks(unittest.TestCase):
    def test_reject_direct_feedthrough(self):
        with self.assertRaises(ValueError):
            complex_response([[3.,5.]],np.array([1.,2.]))

    def test_offsets(self):
        f = list(map(Q,[1,2,5,7]))
        coeff = {"0":Q(1), "1":Q(-5,7), "3":Q(2)}
        for order in (1,2):
            c = phase.annihilate(f, coeff, order)
            self.assertEqual(sum(c.values()),0)
            self.assertEqual(c[1],coeff["1"])
            if order == 2:
                self.assertEqual(sum(f[i]*v for i,v in c.items()),0)
        self.assertEqual(phase.annihilate(f,{},1),{})

    def test_trials_against_partial_fractions(self):
        f = np.geomspace(.001,100.,45)
        for tr in json.loads(phase.TRIALS.read_text()):
            g = complex_response(tr["bands"],f)
            angle, gain = np.zeros_like(f), np.zeros_like(f)
            for lo, hi in tr["bands"]:
                angle -= np.arctan(lo/f)
                gain -= .5*np.log((f*f+lo*lo)/(f[0]**2+lo*lo))
                if hi is None:
                    angle += pi/2
                else:
                    angle += np.arctan(hi/f)
                    gain += .5*np.log((f*f+hi*hi)/(f[0]**2+hi*hi))
            np.testing.assert_allclose(-np.angle(g), angle, atol=2e-13)
            np.testing.assert_allclose(np.log(abs(g/g[0])),gain,atol=2e-13)


@unittest.skipUnless(os.getenv("NIU_WORKBOOK"), "set NIU_WORKBOOK for source replay")
class SourceChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.src = rel.load(Path(os.environ["NIU_WORKBOOK"]))

    def test_verify_aggregates(self):
        files = rel.comparisons(self.src) | phase.analysis(self.src)
        self.assertEqual(len(files),5)
        rel.verify(files)

    def test_full_and_all_one_frequency_deletions(self):
        for code in rel.NAMES:
            full = self.src[code]
            for data in [full]+[full[:i]+full[i+1:] for i in range(len(full))]:
                x = [f*f for f,a in data]
                y = [a*a for f,a in data]
                self.assertAlmostEqual(single_lp(x,y)**.25,
                                       float(rel.one_pole(x,y)[2])**.25, places=9)

    def test_additive_by_gain_elimination(self):
        # At fixed compactified squared time u and profile g, one gain fits
        # every amplitude interval iff (a_i-e)/g_i <= (a_j+e)/g_j for all i,j.
        # The two ordered halves give monotone envelopes in opposite directions.
        for row in rows("relaxation_absolute"):
            f,a = np.asarray(self.src[row["panel"]],float).T
            a = a/max(a)
            lo, hi = 0., 1.
            for _ in range(80):
                u = (lo+hi)/2
                g = 1/np.sqrt((1-u)+u*f*f)
                cross = a[:,None]*g[None,:]
                need = (cross-cross.T)/(g[:,None]+g[None,:])
                if np.triu(need).max() > np.tril(need).max():
                    lo = u
                else:
                    hi = u
            self.assertLessEqual(need.max(), float(row["one_high"])+1e-11)
            self.assertGreaterEqual(need.max(), float(row["one_low"])-1e-11)

    def test_exact_log_response(self):
        # Test the production interval formulas at zero, finite and infinite rates.
        for f in (Q(1,20), Q(2), Q(10)):
            for t in (Q(0), Q(2,3), Q(50000), None):
                lag, gain = phase.response(f,t,Q(1))
                if t is None:
                    expected = pi/2
                    change = -log(f)
                else:
                    expected = np.arctan(float(t/f))
                    change = log(abs(complex(1,t/f))/abs(complex(1,t)))
                self.assertAlmostEqual(float(lag.mid), expected)
                self.assertAlmostEqual(float(gain.mid), change)
        with self.assertRaises(ValueError):
            phase.support([Q(1)], {}, {0:Q(1)})
        with self.assertRaises(ValueError):
            phase.upper([Q(1)], [Q(1)], [Q(1)], dict(phase=[0,0], bands=[[1,2]], free=False))

    def test_phase_support_and_residues(self):
        f,a = np.array(self.src["2a"],float).T
        lag = -np.array(self.src["2b"],float)[:,1]
        trials = json.loads(phase.TRIALS.read_text())
        for tr,row in zip(trials,rows("phase_joint"),strict=True):
            g = complex_response(tr["bands"],f)
            k = sqrt(max(abs(g)/a)/min(abs(g)/a))
            self.assertLessEqual(k,tr["K"])
            self.assertAlmostEqual(k,float(row["trial_factor"]),places=8)
            c,d = tr["phase"]
            hi = max(abs(np.degrees(c+d*f-np.angle(g))-lag))
            lo = quadrature_lower(tr,f,a,lag)
            self.assertTrue(0 <= hi-lo < .002)
            self.assertTrue(-1e-8 <= float(row["upper_degrees"])-hi < 1.01e-5)
            self.assertTrue(-1e-8 <= lo-float(row["lower_degrees"]) < 1.01e-5)

    def test_pinned_affine_phase_lp(self):
        f = np.asarray([float(x) for x,y in self.src["2a"]])
        lag = -np.array(self.src["2b"],float)[:,1]
        row, = rows("phase_pinned")
        residual = lag-np.degrees(np.arctan(2*pi*f*float(row["tau_s"])))
        m = np.column_stack((np.ones(len(f)),f))
        a = np.c_[np.r_[m,-m], -np.ones(2*len(f))]
        lp = linprog([0,0,1], a, np.r_[residual,-residual],
                     bounds=[(None,None),(None,None),(0,None)])
        self.assertTrue(lp.success)
        self.assertAlmostEqual(lp.fun, float(row["affine_deg"]), places=6)
        self.assertAlmostEqual(max(abs(residual)), float(row["fixed_deg"]), places=6)
        self.assertAlmostEqual(np.ptp(residual)/2, float(row["offset_deg"]), places=6)


if __name__ == "__main__":
    unittest.main()
