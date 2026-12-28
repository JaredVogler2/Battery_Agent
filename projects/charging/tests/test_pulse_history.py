"""Offline checks for suffix charge comparison with unknown RC initial states."""
from math import exp, expm1, log1p
from pathlib import Path
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import pulse_history as ph


def wave(edges, heights, end):
    return np.asarray(edges, float), np.asarray(heights, float), float(end)


def integrated(w, windows):
    """Intersect each interval separately with each backward window."""
    edges, levels, _ = w
    return sum(y*np.maximum(0., np.minimum(windows, b)-a)
               for a, b, y in zip(edges[:-1], edges[1:], levels, strict=True))


def exponential(w, rate):
    """Terminal convolution with exp(-rate*lag), including constant storage."""
    edges, levels, _ = w
    if rate == 0:
        return sum(levels*np.diff(edges))
    return sum(y*exp(-rate*a)*(-expm1(-rate*(b-a)))/rate
               for a, b, y in zip(edges[:-1], edges[1:], levels, strict=True))


def random_wave(rng, scale):
    widths = rng.uniform(.002, .08, rng.integers(2, 13))
    return wave(np.r_[0., np.cumsum(widths)], scale*rng.uniform(.25, 1., len(widths)),
                scale*rng.uniform(.25, 1.))


def simulate(w, rest, initial, rates, weights, resistance, storage):
    """Run parallel-RC elements in series forward from the start of rest.

    The measured dip starts at the end of rest. For each mode the dynamics
    under load are dv/dt = weight*current - rate*v.
    """
    edges, levels, end = w
    baseline = initial*np.exp(-rates*rest)
    states = baseline.copy()
    blocked = 0.
    for dt, level in zip(np.diff(edges)[::-1], levels[::-1], strict=True):
        states += (weights*level/rates-states)*(-np.expm1(-rates*dt))
        blocked += storage*level*dt
    return sum(states-baseline) + resistance*end + blocked


class HistoryFactor(unittest.TestCase):
    def test_attainment_and_limits(self):
        self.assertAlmostEqual(ph.history_factor(1., 1.), .25)
        for rest, duration in ((5., .301), (3600., .15), (.01, 2.), (.5, .5)):
            factor = ph.history_factor(rest, duration)
            peak = log1p(duration/rest)/duration
            actual = exp(-peak*rest)*(-expm1(-peak*duration))
            self.assertAlmostEqual(factor, actual, places=12)
            self.assertAlmostEqual(factor, ph.history_factor(rest*1000, duration*1000),
                                   places=12)
            self.assertLessEqual(factor, min(1., duration/(np.e*rest))+1e-13)
            for rate in peak*np.geomspace(.0001, 100., 83):
                loss = exp(-rate*rest)-exp(-rate*(rest+duration))
                self.assertLessEqual(loss, factor+1e-13)

    def test_signed_initial_state_can_reverse_a_naive_comparison(self):
        low = wave([0, 1], [1], 1)
        high = wave([0, 1], [2], 2)
        q = ph.ratio(low, high)
        params = np.array([np.log(2.)]), np.ones(1), .3, .2
        small = simulate(low, 1., np.array([-1.]), *params)
        large = simulate(high, 1., np.array([1.]), *params)
        self.assertLess(large, q*small)
        # The two independently signed modes achieve the error bound together.
        self.assertAlmostEqual(q*small-large, (1+q)*ph.history_factor(1., 1.))


class SuffixRatio(unittest.TestCase):
    def test_flat_unequal_durations_and_isolated_endpoint(self):
        low = wave([0, 2], [2], 2)
        for duration, end, expected in ((2., 6., 3.), (5., 6., 3.), (1., 6., 1.5),
                                        (2., 1., .5), (1., 0., 0.)):
            self.assertAlmostEqual(ph.ratio(low, wave([0, duration], [6], end)), expected)

    def test_interior_minimum_and_signed_oldest_interval(self):
        low = wave([0, 1, 3, 5], [1, 3, 1], 1)
        high = wave([0, 2, 3, 5], [4, 1, 8], 4)
        self.assertAlmostEqual(ph.ratio(low, high), 9/7)
        # The high pulse extends into a negative tail after the low pulse ends.
        high = wave([0, 3, 5, 7], [5, 4, -2], 5)
        self.assertAlmostEqual(ph.ratio(low, high), 19/9)
        for tail in (-11.5, -12.):
            high = wave([0, 3, 5, 7], [5, 4, tail], 5)
            self.assertEqual(ph.ratio(low, high), 0.)

    def test_irregular_prefixes_and_exponential_modes(self):
        rng = np.random.default_rng(913)
        for n in range(75):
            low, high = random_wave(rng, .2), random_wave(rng, 1.3)
            if n % 2:
                high[1][-1] *= -.25
            # Include all breakpoints as well as interior points and the tail.
            windows = np.r_[low[0][1:], high[0][1:], np.geomspace(1e-6, 2., 401)]
            relative = integrated(high, windows)/integrated(low, windows)
            expected = max(0., min(min(relative), high[2]/low[2]))
            q = ph.ratio(low, high)
            self.assertAlmostEqual(q, expected, places=11)
            if q > 0:
                for rate in (0., 1e-6, .1, 1., 10., 100., 1e4):
                    self.assertGreaterEqual(exponential(high, rate)+1e-13,
                                            q*exponential(low, rate))

    def test_independent_random_initial_states(self):
        rng = np.random.default_rng(914)
        for _ in range(90):
            low, high = random_wave(rng, .14), random_wave(rng, 1.5)
            params = (10.**rng.uniform(-3., 3., 8), rng.uniform(.1, 2., 8),
                      rng.uniform(0., 1.), rng.uniform(0., 1.))
            dips, errors = [], []
            for w in (low, high):
                rest = 10.**rng.uniform(-1., 3.)
                initial = rng.uniform(-.2, .2, 8)
                measured = simulate(w, rest, initial, *params)
                ideal = simulate(w, rest, np.zeros(8), *params)
                bound = sum(abs(initial))*ph.history_factor(rest, w[0][-1])
                self.assertLessEqual(abs(measured-ideal), bound+1e-12)
                dips.append(measured)
                errors.append(bound)
            self.assertLessEqual(ph.ratio(low, high)*(dips[0]-errors[0]),
                                 dips[1]+errors[1]+1e-12)


class RestCorrection(unittest.TestCase):
    def test_minimax_adversarial_pair(self):
        # Opposite signed states are indistinguishable from the extra
        # measurement, yet force the announced worst error.
        for L,T,s in [(4,.1,.25),(1,.3,.1),(3,.03,1),(1,2,.8),(5,.09,.5)]:
            c,m = ph.correction(L,T,s)
            a,b = ph.extrema(L,T,s,c)
            f1,g1 = ph.decay(L,T,s,a)
            f2,g2 = ph.decay(L,T,s,b)
            w = g2/(g1+g2)
            self.assertAlmostEqual(w*g1-(1-w)*g2,0.,places=12)
            self.assertAlmostEqual(w*f1-(1-w)*f2,m,places=12)
            self.assertTrue(0<c<T/s)
            slope,worse = ph.correction(L,T,s,'slope')
            self.assertLess(m,min(worse,ph.history_factor(L,T)))
            for coeff,limit in [(c,m),(slope,worse)]:
                k = np.geomspace(.0001/L,100/(L-s),10001)
                residual = (1+coeff)*np.exp(-L*k)-np.exp(-(L+T)*k)-coeff*np.exp(-(L-s)*k)
                self.assertLessEqual(max(abs(residual)),limit+1e-12)
        with self.assertRaises(ValueError):
            ph.correction(1,1,1)

    def test_prior_current_and_baseline(self):
        # Nonzero signed rest currents, unequal sampling and opposite initial
        # states. Compare to direct propagation under a piecewise constant drive.
        rng = np.random.default_rng(916)
        rates = np.array([.08,.7,4.,40.,400.])
        r = np.array([10.,50.,25.,18.,8.])
        for _ in range(35):
            pulses = []
            for scale in (.15,1.4):
                times = np.r_[np.linspace(-4,0,81),np.cumsum(rng.uniform(.003,.005,40))]
                amps = np.r_[rng.uniform(-.003,.003,81),rng.uniform(.88,1.1,40)*scale]
                initial = rng.uniform(-50,50,len(rates))
                x = initial.copy()
                y = [x.sum()+12*amps[0]]
                for dt,i,end in zip(np.diff(times),amps[:-1],amps[1:],strict=True):
                    x += (r*i-x)*(-np.expm1(-dt*rates))
                    y.append(x.sum()+12*end)
                volts = 3.-np.array(y)/1000
                rec = ph.reading(times,volts,amps,81,120,.1,'nearest',4.)
                pulses.append((rec,1000*(volts[75]-volts[80]),amps[75]))
            low,prior,prior_i = pulses[0]
            high = pulses[1][0]
            for method in ('slope','minimax'):
                results = ph.adjusted(low,high,.25,prior,prior_i,method)
                for direction in ('down','up'):
                    self.assertLessEqual(results[direction,0,1000],0.)

    def test_selection_and_clocks(self):
        t = np.arange(-41,21)/10
        v = np.ones(len(t))
        i = np.zeros(len(t))
        i[42:] = 1.
        self.assertEqual(ph.reading(t,v,i,42,61,.5,'nearest',5.),'rest')
        i[10] = .04
        self.assertEqual(ph.reading(t,v,i,42,61,.5,'nearest',4.),'background')
        i[10] = 0.
        self.assertEqual(ph.reading(t,v,i,42,61,.55,'nearest',4.),'time')
        x = ph.reading(t,v,i,42,61,.5,'early',4.)
        y = ph.reading(t,v,i,42,61,.5,'late',4.)
        self.assertAlmostEqual(x['duration'],.5)
        self.assertAlmostEqual(y['duration'],.6)
        self.assertEqual(y['lo'][-1],0.)
        self.assertEqual(y['hi'][-1],1.)

    def test_primary_counts_and_matching(self):
        import csv
        with (ph.OUT/'pulse_history_primary.csv').open() as f:
            rows = list(csv.DictReader(f))
        cold = [r for r in rows if r['T']=='10' and r['pair']=='1-3' and r['model']!='HAIDI']
        self.assertEqual(len(cold),20)
        self.assertEqual(sum(float(r['stress_mV'])>5 for r in cold),18)
        self.assertEqual(sum(float(r['change_mOhm'])<0 for r in cold),20)
        screened = [r for r in cold if float(r['max_step'])<=61]
        self.assertEqual(len(screened),19)
        self.assertEqual(sum(float(r['stress_mV'])>5 for r in screened),17)
        warm = {(r['model'],r['cell'],r['soc']):r for r in rows
                if r['pair']=='1-3' and r['T']=='20' and r['status']=='ok' and float(r['max_step'])<=61}
        pairs = [(r,warm.get((r['model'],r['cell'],r['soc']))) for r in screened]
        paired = [(a,b) for a,b in pairs if b is not None]
        self.assertEqual(len(paired),18)
        self.assertEqual([sum(float(z[k]['stress_mV'])>5 for z in paired) for k in [0,1]],[16,0])
        with (ph.OUT/'pulse_history_adjustment.csv').open() as f:
            adj = [r for r in csv.DictReader(f) if r['ms']=='250' and r['method']=='minimax']
            self.assertEqual(sum(int(r['down_1mV']) for r in adj),42)
            self.assertEqual(sum(int(r['at1mV_1mA_1000mV']) for r in adj),29)
        short = [r for r in rows if r['pair']=='short']
        self.assertEqual(len(short),44)
        self.assertTrue(all(float(r['down_mV'])<0 for r in short))
        with (ph.OUT/'pulse_history_matched.csv').open() as f:
            for row in csv.DictReader(f):
                self.assertEqual(int(row['n']),sum(int(row[k]) for k in ('cold_only','warm_only','both','neither')))

    @unittest.skipUnless(os.environ.get('REHM_GEIS'),'optional GEIS_RDC files')
    def test_replay(self):
        data = ph.verify(Path(os.environ['REHM_GEIS']))
        self.assertEqual(len(data['coverage']),270)
        self.assertEqual(sum(r['status']=='triple' for r in data['coverage']),184)
        self.assertTrue(all(int(r['total'])==22 for r in data['adjustment']))


if __name__ == "__main__":
    unittest.main()
