"""A54–59. Synthetic traces, constructed coefficient ranges and data checks."""
from importlib.util import find_spec
from itertools import product
from math import inf
import unittest

import numpy as np

from shared_extract import at, path, ranges, segment, GRID
from voltage import table


class Bounds(unittest.TestCase):
    def test_nonmonotone_fractional_windows(self):
        h = np.array([.1,.4,.2,.3])
        current = np.array([2.,1.,1.,2.])
        signals = np.array([[3.,4.,2.,3.5],[24.,21.,26.,22.]])
        q,z = path(h,current,*signals,a=.1,end=1.2)
        for choice in product((-.1,0.,.1),repeat=4):
            endpoints = np.r_[0.,np.cumsum(h*(current+choice))]
            for x in [.2,.61,.82,1.2]:
                mask = (endpoints[:-1]<=x)&(endpoints[1:]>=x)
                lo,v,t,u = at(q,z,x)
                self.assertTrue(np.all(signals[:,mask] >= np.array([[lo],[t]])))
                self.assertTrue(np.all(signals[:,mask] <= np.array([[v],[u]])))
            for a,b in [(0,.61),(.18,.91),(.83,1.2)]:
                actual = signals @ np.diff(np.clip(endpoints,a,b))/(b-a)
                lo,v,t,u = segment(q,z,a,b)
                self.assertTrue(np.all(actual >= np.array([lo,t])-1e-10))
                self.assertTrue(np.all(actual <= np.array([v,u])+1e-10))

    def test_end_knot(self):
        q,z = path([.5,.5],[2.,2.],[4.,3.],[22.,25.],a=0,end=1.)
        np.testing.assert_equal(at(q,z,1.),[3.,4.,22.,25.])
        np.testing.assert_allclose(segment(q,z,0.,1.),[4.,4.,22.,22.],atol=1e-9)
        for a,end in ((2.,1.),(0.,2.1),(-.1,1.)):
            with self.assertRaises(ValueError):
                path([.5,.5],[2.,2.],[4.,3.],[22.,25.],a=a,end=end)

    def test_overlapping_ranges(self):
        data = np.random.default_rng(19).normal(size=(35,4))
        i,j = np.triu_indices(len(data))
        np.testing.assert_equal(ranges(data,i,j),[data[a:b+1].min(axis=0) for a,b in zip(i,j)])

    def test_nested_exclusions(self):
        data = table('shared_models')
        self.assertEqual(len(data),180)
        for row in data:
            if row['mode']=='combined' and row['cohort']=='primary':
                excluded = row['cell'] in ('BOOST','CC') or row['sign']=='negative'
                self.assertEqual(float(row['required_C'])>.5,excluded)
                if not excluded:
                    self.assertEqual(float(row['drift_C']),0)
        totals = [v for v in table('shared_coefficient')
                  if v['cohort']=='primary' and v['screen']=='True']
        self.assertEqual(sum(int(v['visits']) for v in totals),277)
        self.assertEqual(sum(int(v['fail_10mV_K']) for v in totals),27)


@unittest.skipUnless(find_spec('scipy'),'LP tests require SciPy')
class Relaxations(unittest.TestCase):
    @staticmethod
    def artificial(slopes):
        # Equality between the first two corrected rates gives
        # -2t <= c*y+m <= 2t. The third is a dummy.
        rows = [('direct',(1,-1,0)),('reverse',(-1,1,0))]
        points = {x:[(c,c,-m,-m),(0.,)*4,(0.,)*4]
                  for x,(c,m) in zip(GRID,slopes*15)}
        return [('case',rows,{},points)]

    def test_drift(self):
        from shared_rate import program, result
        batch = self.artificial([(-.01,-.4),(-.01,.4)])
        # At y=0 need opposite errors of 0.2 in each trace.
        self.assertEqual(result(batch,1,'grid')[0],.2)
        self.assertEqual(result(batch,1,'grid',True)[0],.2)
        self.assertEqual(program(batch,1,'grid',True,None).extreme().status,2)

    def test_compact_interval(self):
        from shared_rate import result
        from visit_influence import compact, lp_range
        batch = self.artificial([(.01,-1.),(-.02,.8)])
        # y=60 leaves both discrepancies at -0.4. At t=0.5, y spans [0,90].
        np.testing.assert_allclose(result(batch,1,'grid'),[.2,60.])
        np.testing.assert_allclose(result(batch,1,'grid',True,None),[.2,60.])
        np.testing.assert_allclose(lp_range(batch,1,'grid'),[0,compact(90)])
        self.assertEqual(compact(inf),1.)
        self.assertIsNone(lp_range(self.artificial([(.01,2.),(.01,3.)]),1,'grid'))

    def test_intersection(self):
        from rate_coefficient import minimum
        from visit_influence import deepest, projected
        self.assertEqual(projected([('a',1,-2),('b',-1,2)]),(1.,3.))
        self.assertIsNone(projected([('constant',0,-1.01)]))
        group = dict(a=(0,.5),b=(.2,.9),c=(.23,.41))
        self.assertEqual(minimum(group)[1],'c')
        self.assertAlmostEqual(minimum({'a':group['a']})[0],10.)
        group['d'] = (.6,.8)
        self.assertEqual(minimum(group)[0],inf)
        self.assertEqual(deepest(group)[1],['d'])


if __name__=='__main__':
    unittest.main()
