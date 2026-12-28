"""S08. Independent polygon extrema and rational quadratic bounds."""
import csv
from fractions import Fraction as Q
from itertools import combinations, pairwise
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
import storage_control as m


def vertices(curve,t):
    """Derive half planes by applying the original inequalities to inserted data.

    Obtain each linear functional by sampling its origin and two basis vectors.
    This avoids using the envelope formula for the polygon test.
    """
    def residuals(o,d):
        p = sorted((*curve,m.Point(t,o,d)))
        out = [o,d]
        for a,b in pairwise(p):
            out.extend([b.output-a.output, a.loss-b.loss, b.energy-a.energy,
                        a.output*b.time-b.output*a.time])
        for a,b,c in zip(p,p[1:],p[2:]):
            for key,sign in ((1,1),(2,-1)):
                out.append(sign*((b[key]-a[key])*(c.time-b.time)
                                 -(c[key]-b[key])*(b.time-a.time)))
        return out
    planes = []
    for z,x,y in zip(residuals(Q(0),Q(0)),residuals(Q(1),Q(0)),residuals(Q(0),Q(1))):
        if x!=z or y!=z:
            planes.append((x-z,y-z,-z))
        elif z<0:
            raise ValueError('inconsistent input')
    for (a,b,c),(u,v,w) in combinations(planes,2):
        det = a*v-b*u
        if det:
            o,d = (c*v-b*w)/det,(a*w-c*u)/det
            if all(x*o+y*d>=z for x,y,z in planes):
                yield m.Point(t,o,d)


def quadratic_test(case,group,check_witness=True):
    """Verify the exported upper bound without monotone bisection.

    Overlay affine pooled-energy pieces and check the three Bernstein
    coefficients of the cross-multiplied residual. Split further if needed.
    """
    d,s = Q(case['mismatch_min'])/60,Q(case['scale_fraction'])
    k = (1-s)/(1+s)
    a,b = [group[case['model'],case[col]] for col in ('mode_A','mode_B')]
    left,right = 2+d,8-d
    knots = {left,right}
    knots.update(z+d for z in m.knots(a,False) if left<z+d<right)
    knots.update(z-d for z in m.knots(b,True) if left<z-d<right)
    threshold = Q(case['upper_pp'])

    def pair(t):
        x,y = m.pooled(a,t-d,False),m.pooled(b,t+d,True)
        return x.output,x.energy,y.output,y.energy

    def residual(u,v):
        return threshold*u[1]*v[3]-100*k*u[0]*v[3]+100*u[1]*v[2]/k

    def bound(l,h,depth):
        if min(residual(l,l),residual(h,h))<0:
            return False
        if residual(l,h)+residual(h,l)>=0:
            return True
        if depth>=32:
            raise ValueError('quadratic unresolved')
        mid = tuple((x+y)/2 for x,y in zip(l,h))
        return bound(l,mid,depth+1) and bound(mid,h,depth+1)

    if check_witness:
        t = Q(case['witness_h'])
        o,i,u,j = pair(t)
        achieved = 100*(k*o/i-u/(j*k))
        if not Q(case['lower_pp'])<=achieved<=threshold:
            return False
    return all(bound(l,h,0) for l,h in pairwise(map(pair,sorted(knots))))


class TestStorageControl(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = {t:m.load(t) for t in m.SOURCES}
        with m.OUT.open() as handle:
            cls.cases = list(csv.DictReader(handle))

    def test_polygons(self):
        count = 0
        for groups in self.data.values():
            for group in groups.values():
                for curve in group.values():
                    for a,b in pairwise(curve):
                        t = (a.time+b.time)/2
                        corners = set(vertices(curve,t))
                        low,high = [m.insert(curve,t,v) for v in (False,True)]
                        self.assertIn(low,corners)
                        self.assertIn(high,corners)
                        for p in corners:
                            self.assertTrue(low.output<=p.output<=high.output)
                            self.assertTrue(high.loss<=p.loss<=low.loss)
                        count += 1
        self.assertEqual(count,128)

    def test_affine_pieces(self):
        for groups in self.data.values():
            for group in groups.values():
                for upper in (False,True):
                    eta = m.Efficiency(group,upper)
                    for l,h in pairwise(eta.times):
                        t = (l+h)/2
                        p = m.pooled(group,t,upper,True)
                        self.assertEqual(eta(t),100*p.output/p.energy)

    def test_bernstein_and_replay(self):
        m.run()
        self.assertEqual(len(self.cases),40)
        for case in self.cases:
            self.assertTrue(quadratic_test(case,self.data[int(case['temp_C'])]))
            self.assertTrue(0<=Q(case['upper_pp'])-Q(case['lower_pp'])<=Q(1,100000))
            self.assertTrue(Q(case['optimizer_min_h'])<=Q(case['witness_h'])<=
                            Q(case['optimizer_max_h']))

    def test_order_and_signs(self):
        for temp in self.data:
            for model in ('LFP','Na_HP'):
                rows = [r for r in self.cases if r['model']==model and int(r['temp_C'])==temp]
                self.assertEqual(len(rows),10)
                for a,b in pairwise(rows[:7]):
                    self.assertGreater(Q(a['lower_pp']),Q(b['upper_pp']))
                for plain,scaled in ((0,7),(3,8)):
                    self.assertGreater(Q(rows[plain]['lower_pp']),Q(rows[scaled]['upper_pp']))
                self.assertLess(Q(rows[9]['upper_pp']),0)
                self.assertGreater(Q(rows[2]['lower_pp']),0)
                self.assertEqual(Q(rows[3]['lower_pp'])>0,model=='LFP')
                self.assertLess(Q(rows[8]['upper_pp']),0)
        # Independent floating comparison for cold HAIDI, CP minus CC.
        for i,expected in ((0,.479908),(3,.351773),(7,.109046)):
            self.assertAlmostEqual(float(self.cases[i]['lower_pp']),expected,delta=2e-6)

    def test_thresholds(self):
        count = 0
        for case in self.cases:
            if not case['cutoff_lower_min']:
                continue
            count += 1
            lo,hi = (Q(case[f'cutoff_{k}_min']) for k in ('lower','upper'))
            self.assertEqual(hi-lo,Q(1,10000))
            for d in (lo,hi):
                # At the low endpoint some target must beat zero. The high
                # endpoint must satisfy a zero upper bound on the whole domain.
                trial = dict(case,mismatch_min=d,upper_pp='0')
                self.assertEqual(quadratic_test(trial,self.data[int(case['temp_C'])],False),d==hi)
        self.assertEqual(count,5)

    def test_bad_data_and_scale(self):
        curve = next(iter(self.data[10]['LFP','CP'].values()))
        with self.assertRaises(ValueError):
            m.insert(curve,Q(0),False)
        with self.assertRaises(ValueError):
            m.shape(curve[::-1])
        with self.assertRaises(ValueError):
            m.maximize(None,None,Q(1),Q(1))


if __name__=='__main__':
    unittest.main()
