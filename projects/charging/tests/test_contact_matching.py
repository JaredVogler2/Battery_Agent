"""C73–74. Independent checks of complex interpolation and storage costs."""
from cmath import phase
import csv
from decimal import Decimal as D, localcontext
from fractions import Fraction as Q
from math import degrees, prod
import os
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
import contact_matching as m


def saved(name):
    with (m.OUT/f'contact_matching_{name}.csv').open() as stream:
        return list(csv.DictReader(stream))


def decimal(q):
    return D(q.numerator)/D(q.denominator)


def reference_floor(freq, eps):
    """Rationalize every square-root difference before decimal evaluation."""
    with localcontext() as ctx:
        ctx.prec = 90
        f = list(map(decimal, freq))
        loss = sum(u*prod((u+v+2*(u*v).sqrt())/abs(u-v) for v in f if v != u)
                   for u in f)
        return max(D(0), 2*(sum(u.sqrt() for u in f)**2-decimal(eps)*loss))


def network(f, r, gains, modes):
    s = 1j*float(f)
    z = float(r)+1/s+sum(float(w)/(s+float(t)) for t, w in modes)
    return float(gains)/(s*z)


class MatchingTests(unittest.TestCase):
    def test_positive_networks_and_exact_identity(self):
        phase_rows = saved('phase')
        fits = {row['test']:row for row in saved('fits')}
        self.assertEqual(len(phase_rows), 19)
        for name, case in m.CASES.items():
            sample = [row for row in phase_rows if row['test']==name]
            freq = [Q(row['Hz']) for row in sample]
            rates = list(map(Q, case[4].split()))
            x, ratio, gx, gy = map(Q, case[:4])
            y = ratio*x
            shift = (20*x-y)/19
            self.assertEqual((y-shift)/(x-shift), 20)
            low, high = m.matching(freq, rates, shift)
            self.assertEqual([t for t,w in low], rates[::2])
            self.assertEqual([t for t,w in high], rates[1::2])
            self.assertTrue(all(w>0 for t,w in low+high))
            signed = high + [(t, -w) for t,w in low]
            # Independent rational identity away from the matching nodes.
            # Clearing denominators yields degree at most 2*n in s.
            for j in range(len(rates)+1):
                s = Q(j, 7)
                actual = sum(w/(s+t) for t,w in signed)
                expected = shift*(1-prod(s*s+f*f for f in freq)/prod(s+t for t in rates))
                self.assertEqual(actual, expected)
            for f, row in zip(freq, sample):
                self.assertEqual(sum(w*t/(f*f+t*t) for t,w in signed), shift)
                self.assertEqual(sum(w/(f*f+t*t) for t,w in signed), 0)
                for r, gain, key in ((x,gx,'enhanced_deg'), (y,gy,'weak_deg')):
                    lo = network(f,r,gain,low)
                    hi = network(f,r-shift,gain,high)
                    self.assertLess(abs(hi-lo), 1e-13)
                    self.assertAlmostEqual(-degrees(phase(lo)), float(row[key]), delta=5.1e-9)
            W = sum(w for t,w in high)
            self.assertAlmostEqual(float(W), float(fits[name]['W_high']), delta=6e-10)
            self.assertGreater(decimal(W/shift), m.cost(freq))
            self.assertLess(max(float(fits[name][k]) for k in ('low_error','high_error')), .05)

    def test_cost_attainment_and_limit(self):
        # One frequency f=4 with minimum rate 3. Optimal rates are 3 and 8.
        _, high = m.matching([Q(4)], [Q(3), Q(8)], Q(1))
        self.assertEqual(high, [(Q(8), Q(16))])
        self.assertEqual(m.cost([Q(4)], Q(3)), D(16))
        # (t²+1)(t²+16)=(t²-9t+4)²+18t(t-2)². Approach the
        # alternating support 0, (9-sqrt(65))/2, 2, (9+sqrt(65))/2.
        with localcontext() as ctx:
            ctx.prec = 64
            root = D(65).sqrt()
            t = [Q(1,10**30), Q((9-root)/2), Q(2), Q((9+root)/2)]
            nodes = [Q(1), Q(4)]
            _, high = m.matching(nodes, t, Q(1))
            excess = sum(w for t,w in high)-18
            self.assertGreater(excess, 0)
            self.assertLess(excess, Q(1,10**28))
            self.assertLess(abs(m.cost(nodes)-18), D('1e-44'))
        for tag in m.CASES:
            vals = [D(r['normalized_cost']) for r in saved('limits') if r['test']==tag]
            self.assertEqual(len(vals), 5)
            self.assertTrue(all(a<b for a,b in zip(vals, vals[1:])))

    def test_noise_exact_cases(self):
        for eps in (Q(0), Q(1,7), Q(1,2), Q(3,5), Q(1)):
            cases = [([Q(7,3)], 2*Q(7,3)*(1-eps)),
                     ([Q(4),Q(1)], 2*(9-15*eps)),
                     ([Q(1),Q(4),Q(9)], 2*(36-156*eps))]
            for freq, value in cases:
                floor = m.noisy_floor(freq, eps)
                error = max(Q(0), value)-floor
                self.assertGreaterEqual(error, 0)
                self.assertLess(error, Q(1,10**20))

    def test_noise_subsets_and_fast_mode(self):
        full = [Q(row['Hz']) for row in saved('phase') if row['test']=='all']
        rows = saved('noise')
        self.assertEqual(len(rows), len(m.SUBSETS))
        for row in rows:
            eps = Q(row['error_over_shift'])
            sub = [full[i] for i in map(int,row['subset'].split())]
            for freq, key in ((full,'all_floor'), (sub,'subset_floor')):
                floor = m.noisy_floor(freq, eps)
                diff = reference_floor(freq, eps)-decimal(floor)
                self.assertGreaterEqual(diff, -D('1e-24'))
                self.assertLess(diff, D('1e-20'))
                self.assertTrue(0 <= floor-Q(row[key]) < Q(1,10**6))
            # An extra mode t/(t+s) approximates unit series resistance.
            t = Q(row['uniform_example_W_per_shift'])
            self.assertEqual(t*eps, max(full))
            for f in full:
                self.assertLess(f*f/(f*f+t*t), eps*eps)
            self.assertLess(float(row['max_error_high']), .05)

    def test_reject_degenerate_inputs(self):
        for freq, rates, shift in [([],[],1), ([1],[1,2],0), ([1],[1,1],1),
                                   ([1,1],[1,2,3,4],1), ([1],[2,1],1), ([-1],[1,2],1)]:
            with self.assertRaises(ValueError):
                m.matching(list(map(Q,freq)), list(map(Q,rates)), Q(shift))
        with self.assertRaises(ValueError):
            m.cost([Q(1)], Q(-1))
        with self.assertRaises(ValueError):
            m.noisy_floor([Q(1)], Q(2))
        with self.assertRaises(ArithmeticError):
            m.noisy_floor([Q(1), Q(1)+Q(1,10**40)], Q(1,10))

    @unittest.skipUnless(os.getenv('NIU_WORKBOOK'), 'optional workbook replay')
    def test_raw_replay(self):
        rows = m.contact(Path(os.environ['NIU_WORKBOOK']))
        m.verify(m.demonstrate(rows))
        peaks = [max(row[i] for row in rows) for i in (1, 2)]
        delta = Q(15)-Q(39,19)
        for row in saved('noise'):
            t = Q(row['uniform_example_W_per_shift'])
            modes = [(t, t*delta)]
            worst = max(abs(abs(network(f, r-delta, gain, modes))-float(z/peak))
                        for f,x,y in rows for r,gain,z,peak in
                        ((15,1.012,x,peaks[0]),(54,1.135,y,peaks[1])))
            self.assertAlmostEqual(worst, float(row['max_error_high']), delta=5.1e-10)


if __name__ == '__main__':
    unittest.main()
