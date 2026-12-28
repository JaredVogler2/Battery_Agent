"""C63–64. Synthetic constraints, stored aggregates and an optional direct LP."""
import csv
from itertools import combinations, product
from math import exp, log, sqrt
import os
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import particle_kinetics as m


def saved(tag):
    with (m.OUT/f'particle_kinetics_{tag}.csv').open() as f:
        return list(csv.DictReader(f))


def particle(size,resistance=1):
    return m.Particle(size,size,resistance/size**2,1/size,size**3,1,1)


class Kinetics(unittest.TestCase):
    def test_ideal_law_and_rounding(self):
        data = [particle(s) for s in (1,2,3,4)]
        for sem in (None,0.,.1):
            for rounding in (False,True):
                _,boxes,weights = m.model(data,(-2,3,-1),rounding,sem)
                self.assertAlmostEqual(m.solve(boxes,weights)[0],0)
        for r in m.compare(data):
            if r['law'] in ('footprint','active_area'):
                self.assertAlmostEqual(r['worst_factor'],1)
        with self.assertRaises(ValueError):
            m.read(Path(__file__))

    def test_three_column_cycle_needed(self):
        # All pairs permit 3/4, but the 3-cycle forces 1.
        vals = [[1,-1,0],[0,1,-1],[-1,0,1]]
        boxes = [[(v,v) for v in row] for row in vals]
        self.assertEqual(m.solve(boxes,[1,1,1])[0],1)
        for j,k in combinations(range(3),2):
            self.assertEqual(m.solve([[row[j],row[k]] for row in boxes],[1,1])[0],.75)

    def test_group_holdout(self):
        # Repeated dimensions must be withheld together, even if their
        # corresponding fitted resistances would help predict each other.
        g = [particle(1,1),particle(1,2),particle(2,10)]
        result = list(m.compare(g))[1]
        self.assertEqual(result['law'],'footprint')
        self.assertAlmostEqual(result['worst_factor'],10.)
        self.assertAlmostEqual(result['typical_factor'],sqrt(50.))

    def test_continuum_oracle(self):
        # Directly score every pairwise crossing, including inactive lines.
        for lines in [[(-7,4),(1,1),(0,-3),(-7,2),(2,-1)],
                      [(0,1),(0,-1),(-1,2)],[(2,1),(3,1),(1,1)]]:
            for left,right in [(0.,1.),(.4,.5),(.6,.7)]:
                xs = [left,right]+[(b-d)/(c-a) for (a,b),(c,d) in combinations(lines,2) if a!=c]
                optimum = min(max(a*x+b for a,b in lines) for x in xs if left<=x<=right)
                self.assertAlmostEqual(optimum,m.lower_envelope(lines,left,right)[0])
        # With R inversely proportional to C^(3/4), t=3/7.
        data = [m.Particle(1,1,s**-3,1,s**4,1,1) for s in (1.,2.,3.)]
        delta,t = m.variable_pair(data,'r',0.,.4,.5)
        self.assertAlmostEqual(delta,0)
        self.assertAlmostEqual(t,3/7,places=3)

    def test_contact_interval(self):
        boxes = [(2,4),(3,7),(11,12)]
        self.assertEqual(m.spread(boxes),min(max(v)/min(v) for v in product(*boxes)))
        self.assertEqual(m.spread([(1,10),(3,5),(4,8)]),1)
        r = list(m.contact([particle(1,t) for t in (1,3,9)]))[0]
        self.assertAlmostEqual(r['R_area_ratio'],8.995/1.005)
        self.assertAlmostEqual((1-r['equal_loss_allowance'])**2*r['R_area_ratio'],1)

    def test_aggregate_consistency(self):
        audit, = saved('audit')
        self.assertEqual((audit['n'],audit['distinct_dimensions'],audit['D_consistent']),('16','14','16'))
        self.assertTrue(float(audit['thermal_low_mV'])<25.693<float(audit['thermal_high_mV']))
        rows = saved('joint')
        self.assertEqual(len(rows),54)
        for row in rows:
            self.assertLessEqual(float(row['min_factor']),float(row['worst_subset_factor']))
        for row in saved('family'):
            self.assertEqual(row['lower_factor'],row['upper_factor'])
            for sub in rows:
                if sub['rounding']=='True' and sub['deleted']==row['removed']:
                    self.assertGreaterEqual(float(sub['min_factor']),float(row['lower_factor']))
        for row in saved('heldout'):
            self.assertAlmostEqual(exp(float(row['mean_abs_log'])),float(row['typical_factor']))
            self.assertAlmostEqual(sqrt(float(row['range_ratio'])),float(row['in_sample_minimax_factor']))
        for row in saved('contact'):
            self.assertAlmostEqual(1-float(row['contact_only_fraction']),1/float(row['R_area_ratio']))

    @unittest.skipUnless(os.environ.get('PB_TABLE_S1'),'optional source and linear programming check')
    def test_direct_lp(self):
        # Independent regression in the original log coordinates.
        import numpy as np
        from scipy.optimize import linprog
        data = m.read(Path(os.environ['PB_TABLE_S1']))
        def oracle(subset,powers,sem):
            n = len(subset)
            rows,limits = [],[]
            bounds = [(None,None)]*3
            for i,p in enumerate(subset):
                size = sqrt(p.u*p.v)
                bounds.append((None,None) if sem is None else
                              (log(size*(1-sem)),log(size*(1+sem))))
                for j,(obs,h) in enumerate(((p.r,.005),(p.c,.005),(p.d,.0005))):
                    for sign in (1,-1):
                        row = np.zeros(n+4)
                        row[j],row[3+i],row[-1] = sign,sign*powers[j],-1
                        rows.append(row)
                        limits.append(sign*log(obs+sign*h))
            out = linprog([0]*(n+3)+[1],rows,limits,bounds=bounds+[(0,None)])
            self.assertTrue(out.success)
            return exp(out.fun)
        for law,powers in [('self_similar',(-2,3,-1)),('fixed_depth',(-2,3,-3)),('area_only',(-2,2,-2))]:
            for size,sem in [('free',None),('SEM_0pct',0.),('SEM_10pct',.1)]:
                row = next(r for r in saved('joint') if r['law']==law and r['size']==size
                           and r['rounding']=='True' and r['deleted']=='0')
                self.assertAlmostEqual(oracle(data,powers,sem),float(row['min_factor']))
        # The post-hoc exponent and most favorable two deletions have
        # a direct witness, independently of the fitted length solver.
        best = saved('family')[-1]
        q = float(best['witness_capacity_power'])
        self.assertAlmostEqual(oracle([p for i,p in enumerate(data) if i not in (1,2)],
                                      (-2,q,-q),None),float(best['upper_factor']))


if __name__=='__main__':
    unittest.main()
