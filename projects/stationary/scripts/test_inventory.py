"""S10–11 independent budget, ordered-slope and replay checks."""
import csv
from fractions import Fraction as Q
from itertools import pairwise
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
import inventory as m


def ordered(path,w,proxy,band):
    """Vertex dynamic program, using weights of states rather than increments."""
    states = [-w[0],*(a-b for a,b in pairwise(w)),w[-1]]
    x = sorted(set(path)|{u for u,v in proxy})
    levels = {m.LOW,m.HIGH}
    for u,v in proxy:
        levels.update((v-band,v+band))
    # A vertex of an ordered box polytope has every constant run pinned
    # to a bound on at least one of its coordinates.
    dp = {m.LOW:(Q(0),Q(0))}
    for a,b in pairwise(x):
        mass = sum(val for point,val in zip(path,states) if point>=b)
        nxt = {}
        for s in levels:
            if not m.LOW<=s<=m.HIGH:
                continue
            if any((z<=a and s<v-band) or (z>=b and s>v+band) for z,v in proxy):
                continue
            eligible = [pair for u,pair in dp.items() if u<=s]
            if eligible:
                cost = s*(b-a)*mass
                nxt[s] = min(p[0] for p in eligible)+cost,max(p[1] for p in eligible)+cost
        dp = nxt
    return min(p[0] for p in dp.values()),max(p[1] for p in dp.values())


class TestInventory(unittest.TestCase):
    def test_moving_backwards(self):
        path = list(map(Q,(0,2,1,3,1)))
        w = list(map(Q,(1,-1,-1,1)))
        proxy = [(Q(0),Q('1.8')),(Q(1),Q('2.1')),(Q(3),Q('2.5'))]
        for p,band in (((),Q(0)),(proxy,Q(0)),(proxy,Q('.2'))):
            a,b = m.extrema(path,w,p,band)
            self.assertEqual((a,b),ordered(path,w,p,band))
            self.assertEqual((-b,-a),m.extrema(path,[-u for u in w],p,band))
        # Returning to the starting state cannot create an inventory term.
        self.assertEqual(m.extrema([Q(0),Q(1),Q(0)],[1,1]),(0,0))
        self.assertEqual(m.extrema([Q(0),Q(1),Q(0)],[1,1],convex=False),(0,0))

    def test_sweep_support(self):
        for temp in (10,25):
            rates,cases = m.trajectories(temp,'counter')
            w = [v/5 for i in range(len(rates)) for v in m.objective(i,cases)[2]]
            for _,x,proxy in cases.values():
                for band in map(Q,('0','.025','.05','.1')):
                    self.assertEqual(m.extrema(x,w,proxy,band),ordered(x,w,proxy,band))

    def test_charge_perturbation(self):
        # For constant marginal value HIGH this realizes additive changes
        # with the most adverse signs simultaneously.
        _,cases = m.trajectories(10,'counter')
        result = m.analyze(10,'counter','0.1',0,cases,'pooled')
        self.assertTrue(Q(result['convex_hi'])<0<Q(result['net_error_outer_hi']))
        raw = Q(result['change'])/1000
        _,_,w,_ = m.objective(0,cases)
        for direction in (-1,1):
            v = raw
            for _,x,_ in cases.values():
                for i,k in enumerate(w):
                    q = x[i+1]-x[i]+direction*(1 if k>0 else -1)*Q('.0001')
                    v += k*m.HIGH*q
            self.assertTrue(Q(result['net_error_outer_lo'])<=1000*v<=Q(result['net_error_outer_hi']))

    def test_cold_witness(self):
        # A single explicit charge perturbation for the only pooled
        # unanchored convex exclusion among the ten settings.
        _,cases = m.trajectories(10,'counter')
        first,second,w,_ = m.objective(0,cases)
        low = high = second-first
        d = Q('.0001')
        for e,x,_ in cases.values():
            # Increment errors (+d,-d,-d,+d) sum to zero, so the
            # beginning and end of this block keep their charge.
            z = [x[0],x[1]+d,x[2],x[3]-d,x[4]]
            a,b = ordered(z,w,(),Q(0))
            self.assertEqual((a,b),m.extrema(z,w))
            for (u,v),(i,o) in zip(pairwise(z),e):
                self.assertGreater(i-m.HIGH*max(0,v-u),o)
            low += a
            high += b
        self.assertLess(low,0)
        self.assertTrue(Q('.08899')<1000*high<Q('.08900'))

    def test_budgets(self):
        data = list(m.equal_output())
        self.assertEqual(len(data),10)
        for r in data:
            h,l = Q(r['first_hi_mWh']),Q(r['second_lo_mWh'])
            e = Q(r['equalize_mWh'])
            self.assertLessEqual(abs(e-max(0,l-h)/4),Q(2,10**9))
            self.assertLessEqual(abs(Q(r['erase_mWh'])-max(0,min(-h,l))/2),Q(2,10**9))
        pooled = next(r for r in data if r['cell']=='pooled' and Q(r['input_scale'])==0)
        self.assertTrue(Q('5.3546')<Q(pooled['equalize_mWh'])<Q('5.3547'))

    def test_against_exports(self):
        with (m.RESULTS/'inventory_contrasts.csv').open() as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows),208)
        for temp in (25,10):
            for r in rows:
                if int(r['temp_C'])!=temp or r['rate']!='sweep':
                    continue
                rates,cases = m.trajectories(temp,r['source'])
                blocks = [m.objective(i,cases) for i in range(len(rates))]
                w = [v/5 for b in blocks for v in b[2]]
                raw = sum(b[1]-b[0] for b in blocks)/5
                for side in ('lo','hi'):
                    b = Q(int(r[f'proxy_{side}_uV']),10**6)
                    values = [ordered(x,w,proxy,b) for _,x,proxy in cases.values()]
                    lo,hi = [raw+sum(v[k] for v in values) for k in (0,1)]
                    self.assertEqual(lo<=0<=hi,side=='hi')
        primary = [r for r in rows if r['source']=='counter' and r['cell']=='pooled' and
                   r['rate']!='sweep']
        self.assertEqual([sum(r[k+'_zero']=='True' for r in primary) for k in
                          ('linear','bounded','convex','rest0','rest50')],[8,10,9,2,3])

    def test_replay(self):
        m.run()


if __name__=='__main__':
    unittest.main()
