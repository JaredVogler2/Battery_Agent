"""Offline cross-checks of the stored reconstructions, independent of NumPy."""
from collections import Counter
import csv
from hashlib import sha256
from itertools import combinations, permutations, product
from math import log10
import unittest

from audit import HERE, SOURCE
from factorial import fit, projection

# These are outputs of optional numerical replays. The full tests recompute
# the numbers. The standard-library tests additionally pin the archive bytes.
PINS = {
    'support':'74d62e5974b3aec85771be4b9c2bcbcc4aee538021d778e10d9c6d8074895ee4',
    'context':'3831870b8afecd384a3f758ee4b2981cae523043125bf9f4c312e07e06748e74',
    'reversals':'29e639b45e409912a29611d3e2b8f424943658ff0eee47895338772adaff42a5',
    'd3':'eeed7fd5949439dbf6a0bb78d1c330946afb3361d1935824e32e4617aa54f3b8',
    'schemes':'df28e5198fec0bb0c0192839f133e6bed3ff3c89553aee22d6e1da68cfcadd9a',
    'triples':'6b087c0dff02c29f5258278667e5bad36d12f85be4e443bdffee50a78bc32bc1',
    'averaged':'4ec670fbeb6902730d2e95a62ed8f637753b95d1b45bea7d4b92e53c3c062215',
    'setpoint':'4bcd1a576be254b959ca58ce4f600326254f0a84b9a50eb0ff9fe238b3b3f24b',
}


def rows(name):
    with (HERE/(name+'.csv')).open() as f:
        return list(csv.DictReader(f))


def intercept(table):
    """Solve the three normal equations by elimination for a numerical check."""
    xs = [(1000/(t+273.15)-1000/253.15, sum(map(log10,v))/len(v))
          for t,v in table.items() if v]
    a = [[sum(x**(i+j) for x,y in xs) for j in range(3)] +
         [sum(x**i*y for x,y in xs)] for i in range(3)]
    for i in range(3):
        a[i] = [v/a[i][i] for v in a[i]]
        for j in range(3):
            if j != i:
                a[j] = [v-a[j][i]*w for v,w in zip(a[j],a[i])]
    return 10**a[0][-1]


class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.all = {(int(r['id']),r['scheme']):r for r in rows('support')}
        with (SOURCE/'data/curves.csv').open() as f:
            cls.traces = {r['trace']:r for r in csv.DictReader(f) if r['trace'].startswith('Y')}

    def test_pins(self):
        for name,digest in PINS.items():
            self.assertEqual(sha256((HERE/(name+'.csv')).read_bytes()).hexdigest(),digest,name)

    def test_scheme_agreement(self):
        self.assertEqual(len(self.all),633)
        self.assertEqual(len(rows('schemes')),30)
        for r in rows('schemes'):
            a = self.all[int(r['id']),r['scheme']]
            for left,right in [('recipe','recipe'),('lowest_fit_T_C','Tmin_C'),
                               ('n_minus20','n_retained'),('low_minus20','n_retained_low')]:
                self.assertEqual(r[left],a[right])
            for left,right in [('predicted_minus20_mS_cm','prediction_mS_cm'),('log_mae','log_error')]:
                self.assertAlmostEqual(float(r[left]),float(a[right]),delta=5.001e-7)
        self.assertEqual([(j,s) for (j,s),r in self.all.items() if r['fit_pass']=='0'],
                         [(210,'D1'),(210,'D2')])

    def test_context(self):
        common = {i for i in range(1,212) if i != 210}
        band = {i for i in common if self.all[i,'D1']['in_mass_band']=='1'}
        self.assertEqual((len(band),len({self.all[i,'D1']['recipe'] for i in band})),(79,78))
        def flips(scheme,ids):
            # Count inversions by inserting D1-ordered ranks in the new order.
            def order(s):
                return sorted(ids,key=lambda i:float(self.all[i,s]['prediction_mS_cm']))
            ref = order('D1')
            seq = [ref.index(i) for i in order(scheme)]
            return sum(i>j for i,j in combinations(seq,2))
        self.assertEqual(flips('D3',common-{98,99}),637)
        for r in rows('context'):
            s = r['scheme']
            scope = common if r['scope']=='common' else band
            group = [self.all[i,s] for i in scope]
            self.assertEqual(int(r['inversions_vs_D1']),flips(s,scope))
            self.assertEqual(int(r['pairs']),len(group)*(len(group)-1)//2)
            for name in ('raw_mixed','retained_mixed','extrapolated','outside_raw_range'):
                self.assertEqual(int(r[name]),sum(int(q[name]) for q in group))
            self.assertEqual(int(r['no_data']),sum(q['n_retained']=='0' for q in group))
            by_error = sorted(group,key=lambda q:-float(q['log_error']))
            self.assertEqual(int(r['mixed_in_six_largest_errors']),
                             sum(int(q['raw_mixed']) for q in by_error[:6]))
        contrasts = rows('reversals')
        self.assertEqual(sum(float(r['D1_difference'])*float(r['D2_difference'])<0
                             for r in contrasts),3)
        self.assertEqual([r['original'] for r in contrasts if
                          float(r['D2_difference'])*float(r['D3_difference'])<0],['Y053'])

    def test_survivors(self):
        self.assertEqual(len(rows('d3')),140)
        for r in rows('d3'):
            t = r['temperature_C']
            ids = r['reduced_traces'].split()
            k = {j:float(self.traces[j]['k'+t]) for j in ids}
            self.assertEqual(len(k),int(r['reduced_n']))
            peers = [j for j in ids if len(ids)==1 or any(
                i!=j and abs(log10(k[i]/k[j]))<=.10 for i in ids)]
            self.assertEqual([j for j in ids if j not in peers],r['peer_exclusions'].split())
            interim = float(r['interim_k_mS_cm'])
            keep = [j for j in peers if abs(log10(k[j]/interim))<.15]
            self.assertEqual(keep,r['final_traces'].split())
            self.assertEqual([j for j in peers if j not in keep],r['fit_exclusions'].split())
            if t=='-20':
                cal = self.all[int(r['id']),'D3']
                self.assertEqual(r['final_n'],cal['n_retained'])
                self.assertAlmostEqual(float(r['final_fit_k_mS_cm']),float(cal['prediction_mS_cm']),
                                       delta=5.001e-7)
                if r['recipe']=='Y053':
                    self.assertEqual((ids,r['fit_exclusion_cell17_indices'],keep),
                                     (['Y0285','Y0286','Y0290'],'3513 3514',[]))

    def test_selection_coverage(self):
        tr = rows('triples')
        px = set(permutations(range(6),3))
        self.assertEqual({tuple(int(r['i'+str(i)]) for i in range(3)) for r in tr},px)
        self.assertEqual(Counter((r['Y053_kept']=='0',int(r['Y053_higher'])) for r in tr),
                         {(False,0):36,(False,1):37,(True,0):24,(True,1):23})
        for r in tr:
            self.assertEqual(float(r['Y053_fit_mS_cm']) > float(r['Y058_fit_mS_cm']),
                             int(r['Y053_high_selected'])>=2)
        def positions(x):
            return tuple(map(int,x.split()))
        finite = rows('setpoint')
        self.assertEqual(len(finite),360)
        for t, wins in [(-20,102),(-10,78),(0,60)]:
            cases = [r for r in finite if int(r['changed_A_setpoint'])==t]
            self.assertEqual({positions(r['A_positions']) for r in cases},px)
            self.assertEqual(sum(int(r['A_higher']) for r in cases),wins)
        full = rows('averaged')
        self.assertEqual(len(full),580)
        ix = tuple(combinations(range(6),3))
        pair = [r for r in full if r['changed_A_setpoint']=='all']
        self.assertEqual({(positions(r['A_positions']),positions(r['B_positions'])) for r in pair},
                         set(product(ix,ix)))
        self.assertEqual(sum(int(r['A_higher']) for r in pair),200)
        for t,wins in zip(range(-20,61,10),[16,13,10]+[20]*6,strict=True):
            cases = [r for r in full if r['changed_A_setpoint']==str(t)]
            self.assertEqual({positions(r['A_positions']) for r in cases},set(ix))
            self.assertEqual(sum(int(r['A_higher']) for r in cases),wins)

    def test_projection_and_swap(self):
        tr = [q for q in self.traces.values() if q['recipe']=='Y053']
        ts = tuple(range(-10,61,10))
        a = {t:[float(tr[i]['k'+str(t)]) for i in ((0,1) if t<=0 else (0,1,5))] for t in ts}
        b = dict(a)
        b[0] = [float(tr[i]['k0']) for i in (2,5)]
        for table in (a,b):
            self.assertAlmostEqual(intercept(table),fit(table),places=11)
        self.assertAlmostEqual(intercept(a),2.384994178,places=8)
        self.assertAlmostEqual(intercept(b),2.031878378,places=8)
        ratio = (b[0][0]*b[0][1])/(a[0][0]*a[0][1])
        self.assertAlmostEqual(log10(intercept(b)/intercept(a)),
                               float(projection(ts)[1])*log10(ratio)/2,places=12)
        for table in ('setpoint','averaged'):
            results = {r['A_positions']:r for r in rows(table) if r['changed_A_setpoint']=='0'}
            self.assertTrue(all(r['A_kept_minus20']=='0' for r in results.values()))
            self.assertEqual([results[ix]['A_higher'] for ix in ('0 1 5','0 2 5')],['1','0'])


if __name__ == '__main__':
    unittest.main()
