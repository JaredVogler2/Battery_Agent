"""C71–72. Direct projection, synthetic controls and saved bounds."""
import csv
from fractions import Fraction as Q
from math import atan, degrees
import os
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import contact_phase as c


def rows(name):
    with (c.OUT/('contact_phase_'+name+'.csv')).open() as stream:
        return list(csv.DictReader(stream))


def direct(bands,index):
    """Charnes-Cooper program normalizing u_target to one."""
    import numpy as np
    from scipy.optimize import linprog
    a,b,w,*s = np.eye(len(bands)+3)
    constraints=[]
    for (f,X,Y),v in zip(bands,s,strict=True):
        constraints += [a-float(f*X[1])**2*v,-a+float(f*X[0])**2*v,
                        w-float(f*Y[1])**2*(v+b),-w+float(f*Y[0])**2*(v+b)]
    result=[]
    for cost in (b,-b):
        sol = linprog(cost,constraints,np.zeros(len(constraints)),[s[index]],[1.])
        if not sol.success:
            raise AssertionError(sol.message)
        result.append(sol.x[1])
    return result


class TestContact(unittest.TestCase):
    def test_projection(self):
        self.assertEqual(c.restrict([(0,1),(1,0)],[(4,-1)]),(0,2))
        self.assertIsNone(c.restrict([(4,1)],[(3,1)]))

    def test_fixed(self):
        obs=[(Q(3,4),Q(4,5),Q(4,5)),(Q(4,3),Q(3,5),Q(3,5))]
        self.assertEqual(c.times(c.intervals(obs,Q(0)),1),(1,1))
        self.assertEqual(c.circuit(obs,Q(0)),(1,1))

    def test_angles(self):
        for r in (2,5,20,50):
            for t in (.001,.01,.1,1.,10.,100.):
                k = (r*r-1)*t*t/(1+t*t)
                self.assertAlmostEqual(c.gap(k,r),degrees(atan(r*t)-atan(t)),places=8)
        for k in (1,3,6,10,21):
            self.assertLess(c.gap(k,5),c.gap(k,20))

    def test_synthetic_dissipation(self):
        for r in (20,50):
            for loss in (0.,.25,1.):
                z = 11.
                p = (1+loss)**2+z*z
                q = (r+loss)**2+z*z
                self.assertAlmostEqual((q-p)/(r*r-1),1+2*loss/(r+1))
                self.assertAlmostEqual(c.gap((q-p)/p,(r+loss)/(1+loss)),
                                       degrees(atan((r+loss)/z)-atan((1+loss)/z)))

    def test_saved(self):
        best = max((r for r in rows('windows') if float(r['peak_error'])==.05),
                   key=lambda r:float(r['difference_gap']))
        self.assertEqual(best['Hz'],'0.4')
        self.assertGreater(float(best['difference_gap']),17.5)
        self.assertTrue(all(float(r['difference_gap'])<0 for r in rows('windows')
                            if float(r['peak_error'])==.1))
        a = rows('deletions')
        self.assertEqual(len(a),30)
        self.assertGreater(min(float(r['difference_gap']) for r in a),16)
        self.assertGreater(max(float(r['max_ratio']) for r in a),6)

    @unittest.skipUnless(os.getenv('NIU_WORKBOOK'),'optional source and linear programs')
    def test_contact_data(self):
        path = Path(os.environ['NIU_WORKBOOK'])
        for name,content in c.compute(path).items():
            self.assertEqual(name.read_text(),content)
        data = c.contact(path)
        for e in c.BUDGETS:
            bands = c.intervals(data,e)
            for j,(lo,hi) in enumerate(c.bands_for_phase(data,e)):
                l,h = direct(bands,j)
                self.assertAlmostEqual(l,float(lo),delta=1e-7*max(1,l))
                self.assertAlmostEqual(h,float(hi),delta=1e-7*max(1,h))


if __name__=='__main__':
    unittest.main()
