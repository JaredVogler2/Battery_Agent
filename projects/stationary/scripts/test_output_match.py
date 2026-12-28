"""S09. Exact fixed-output polygons and independent comparison checks."""
from fractions import Fraction as Q
from itertools import combinations, pairwise
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
import output_match as m


def vertices(curve,o):
    """Feasible polygon in (time, loss), directly from adjacent shape tests."""
    def residuals(t,d):
        j = next(i for i,p in enumerate(curve) if p.output>o)
        data = (*curve[:j],m.Point(t,o,d),*curve[j:])
        out = [d]
        for a,b in pairwise(data):
            out.extend((b.time-a.time,b.energy-a.energy,a.loss-b.loss,
                        a.output*b.time-b.output*a.time))
        for a,b,c in zip(data,data[1:],data[2:]):
            for key,sign in ((1,1),(2,-1)):
                out.append(sign*((b[key]-a[key])*(c.time-b.time)
                                 -(c[key]-b[key])*(b.time-a.time)))
        return out

    planes = []
    for p,q,r in zip(residuals(Q(0),Q(0)),residuals(Q(1),Q(0)),residuals(Q(0),Q(1))):
        if p!=q or p!=r:
            planes.append((q-p,r-p,-p))
        elif p<0:
            raise ValueError('inconsistent observations')
    for (a,b,c),(u,v,w) in combinations(planes,2):
        det = a*v-b*u
        if det:
            t,d = (v*c-b*w)/det,(a*w-u*c)/det
            if all(i*t+j*d>=k for i,j,k in planes):
                yield m.Point(t,o,d)


class TestOutput(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = m.tables()
        cls.rows = cls.data['output_match']

    def test_polygons(self):
        n = 0
        for temp in m.SOURCES:
            raw = m.read(temp)
            for model in m.MODELS:
                for group in m.sample(raw,model,'2').values():
                    for curve in group.values():
                        for a,b in pairwise(curve):
                            o = (a.output+b.output)/2
                            p = m.bounds(curve,o)
                            corners = set(vertices(curve,o))
                            self.assertIn(p.early,corners)
                            self.assertIn(p.late,corners)
                            for q in corners:
                                self.assertTrue(p.early.time<=q.time<=p.late.time)
                                self.assertTrue(p.late.loss<=q.loss<=p.early.loss)
                            n += 1
        self.assertEqual(n,128)

    def test_terminal_plateau(self):
        c = tuple(m.Point(*map(Q,p)) for p in [(1,2,1),(2,3,'.7'),(4,4,'.6')])
        self.assertFalse(m.issues(c))
        p = m.bounds(c,Q(4))
        self.assertEqual(p.early.time,3)
        self.assertEqual(p.late.time,4)
        self.assertEqual(p.early.loss,p.late.loss)
        with self.assertRaises(ValueError):
            m.bounds(c,Q('4.0001'))

    def test_primary_and_failures(self):
        self.assertEqual(len(self.rows),12)
        for r in self.rows:
            key = r['temp_C'],r['model'],r['repeat']
            if r['failed_curves']:
                self.assertNotIn('knots',r)
                continue
            self.assertEqual(r['CP_subdivisions']+r['CC_subdivisions'],0)
            if r['repeat']=='2':
                self.assertEqual(r['CP_positive'],key[:2]!=(10,'Na_HP'))
                self.assertEqual(r['CP_at_least_half_pp'],key[:2]==(10,'LFP'))
                self.assertFalse(r['CC_positive'])
            group = m.sample(m.read(r['temp_C']),r['model'],r['repeat'])
            for a,b in (m.MODES,m.MODES[::-1]):
                grid = m.knots(group)
                for l,h in pairwise(grid):
                    left = m.margin(group[a],group[b],l)
                    right = m.margin(group[a],group[b],h)
                    x = m.margin(group[a],group[b],(l+h)/2)
                    self.assertLessEqual(x.pp,Q(r[a+'_max_upper_pp']))
                    self.assertLessEqual(2*x.difference,left.difference+right.difference)
        bad = [(r['temp_C'],r['model'],r['repeat'],r['failed_curves'])
               for r in self.rows if r['failed_curves']]
        self.assertEqual(bad,[(10,'LFP','1',4),(10,'LFP','mean',4),(25,'LFP','1',1)])

    def test_witnesses(self):
        cases = self.data['output_match_witnesses']
        self.assertEqual(len(cases),40)
        for r in cases:
            lo,hi = Q(r['lower_pp']),Q(r['upper_pp'])
            if r['allowance_Wh']=='0.000':
                self.assertTrue(lo<=Q(r['chord_pp'])<=hi)
            if r['temp_C']==25 and r['cell']=='pooled' and r['allowance_Wh']=='0.000':
                # Independent floating calculations, in percentage points.
                x,y = {'1':(-.94179,-.43987),'2':(.14406,.69470),
                       'mean':(-.39953,.13137)}[r['repeat']]
                self.assertAlmostEqual(float(lo),x,delta=5.1e-6)
                self.assertAlmostEqual(float(hi),y,delta=5.1e-6)
            if r['temp_C']==25 and r['repeat']=='1':
                self.assertLess(hi,Q('-.03343'))
            if r['temp_C']==25 and r['repeat']=='2':
                self.assertGreater(lo,Q('.05685'))
            if r['temp_C']==10:
                self.assertGreater(lo,Q('.5'))
                self.assertGreater(Q(r['CP_early_h']),Q(r['CC_late_h']))

    def test_exact_envelopes(self):
        # A line optimizer with flat and interior minima.
        self.assertEqual(m.minimum_max([(Q(1),Q(0)),(Q(-1),Q(2))],Q(0),Q(2)),(1,1))
        self.assertEqual(m.minimum_max([(Q(0),Q(1))],Q(0),Q(2))[0],1)
        for r in self.data['output_match_gaps']:
            groups = m.sample(m.read(r['temp_C']),r['model'],r['repeat'])
            t,w = Q(r['exact_output']),Q(r['minimum_lower_min'])/60
            # Check the witness, observed knots and interval midpoints without
            # constructing the optimizing upper envelope.
            knots = m.knots(groups)
            for o in [t,*knots,*[(x+y)/2 for x,y in pairwise(knots)]]:
                entries = [(c,m.bounds(k,o)) for g in groups.values() for c,k in g.items()]
                gap = max([Q(0)]+[x.early.time-y.late.time for i,x in entries for j,y in entries
                                  if i==j or r['comparison']=='all'])
                self.assertGreaterEqual(gap,w)
                if t==o:
                    self.assertLessEqual(60*gap,Q(r['minimum_upper_min']))

    def test_same_output_for_all_cells(self):
        rows = self.data['output_match_cells']
        self.assertEqual(len(rows),4*(26+23+20+18))
        for temp in m.SOURCES:
            for model in m.MODELS:
                r = [p for p in rows if p['temp_C']==temp and p['model']==model]
                cells = {p['cell'] for p in r}
                self.assertEqual(len(cells),4)
                for cell in cells:
                    self.assertGreater(max(Q(p['CP_cell_lower_pp']) for p in r
                                           if p['cell']==cell),0)
                joint = max(Q(p['CP_min_cell_lower_pp']) for p in r)
                self.assertEqual(joint>0,(temp,model)!=(10,'Na_HP'))
                self.assertEqual(joint>=Q(1,2),(temp,model)==(10,'LFP'))

    def test_replay(self):
        m.run()


if __name__=='__main__':
    unittest.main()
