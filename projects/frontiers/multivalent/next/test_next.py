"""F08. Reproducibility and independent optimization checks."""
import csv
from fractions import Fraction as Q
import os
from pathlib import Path
import unittest

import numpy as np
from scipy.optimize import linprog
import transfer as t


class TransferTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with (t.HERE/'pairs.csv').open() as f:
            cls.rows = list(csv.DictReader(f))
        cls.primary = [r for r in cls.rows if r['source']!=t.KNOWN and r['pair']==t.PRIMARY]
        cls.data = [t.point(r) for r in cls.primary]

    def test_saved(self):
        source = os.getenv('ION_DATA_DIR')
        t.run(Path(source) if source else None)

    def test_exclusion_and_uniqueness(self):
        self.assertEqual(len(self.rows),54)
        self.assertEqual(sum(r['source']==t.KNOWN for r in self.rows),16)
        self.assertEqual(len({r[k] for r in self.primary for k in ('jid1','jid2')}),18)
        self.assertEqual(len(self.primary),9)
        self.assertEqual(len({r['source'] for r in self.data}),4)
        self.assertEqual(sum(r['ratio']<=Q(11,10) for r in self.data),7)
        self.assertTrue(all(r['source']!=t.KNOWN for r in t.tables(self.rows)['scores']))

    def test_results_and_weighting(self):
        scores = t.evaluate(self.data,'all')
        result = t.metrics(scores,'combined')
        self.assertEqual(result['mae_raw'],Q(4913,12))
        self.assertEqual(result['raw_all_correct'],7)
        self.assertEqual(result['raw_over100_wrong'],2)
        self.assertEqual(result['mae_zero'],500)
        self.assertEqual(next(t.influence(scores))['raw'],Q(1507,3))
        narrow = [r for r in self.data if r['ratio']<=Q(11,10)]
        result = t.metrics(t.evaluate(narrow,'similar_hops'),'combined')
        self.assertEqual(result['mae_raw'],Q(3697,6))

    def test_no_leakage(self):
        a = t.evaluate(self.data,'all')
        for source in {r['source'] for r in self.data}:
            changed = [dict(r,y=r['y']+999) if r['source']==source else r for r in self.data]
            for v,w in zip(a,t.evaluate(changed,'all')):
                if v['source']==source:
                    for m in t.METHODS:
                        self.assertEqual(v[m+'_error']-w[m+'_error'],999)
        self.assertIsNone(t.calibrate([], 'affine'))

    def test_affine_fit_via_linear_program(self):
        for source in {r['source'] for r in self.data}:
            data = [r for r in self.data if r['source']!=source]
            x,y = np.array([(r['x'],r['y']) for r in data],float).T
            a,b = map(float,t.calibrate(data,'affine'))
            w = np.asarray(t.weights(data),float)
            z = np.column_stack((x,np.ones(len(x))))
            sol = linprog(np.r_[0,0,w], np.c_[np.vstack((z,-z)),-np.tile(np.eye(len(x)),(2,1))],
                          np.r_[y,-y],bounds=[(0,None),(None,None)]+[(0,None)]*len(x))
            self.assertTrue(sol.success)
            self.assertAlmostEqual(sol.fun,w@abs(a*x+b-y))

    def test_monotone_via_endpoint_program(self):
        for u in [0,25,50,62.25,100,125,150,175,200,202.25,225]:
            # Clip individual barrier intervals at zero, then optimize values of f
            # at all endpoints directly. This stricter variant gives the same numbers.
            def limit(row,kind,s):
                return max(0,float(row[kind+'_meV2'])+s*u)-max(0,float(row[kind+'_meV1'])-s*u)
            rects = [[limit(r,k,s) for k in ('relaxed','target') for s in (-1,1)]
                     for r in self.primary]
            knots = sorted({v for rect in rects for v in rect[:2]})
            unit = np.eye(len(knots)+1)
            mat = [unit[i]-unit[i+1] for i in range(len(knots)-1)]
            rhs = [0]*len(mat)
            for x0,x1,y0,y1 in rects:
                mat.extend([unit[knots.index(x0)]-unit[-1], -unit[knots.index(x1)]-unit[-1]])
                rhs.extend([y1,-y0])
            sol = linprog(unit[-1],mat,rhs,bounds=[(None,None)]*len(knots)+[(0,None)])
            self.assertTrue(sol.success)
            self.assertAlmostEqual(sol.fun,float(t.monotone(self.data,u)[0]))

    def test_inversion_ties(self):
        data = [dict(x=0,y=12),dict(x=0,y=-6)]
        self.assertEqual(t.monotone(data,0)[0],9)
        self.assertEqual(t.monotone(data,1)[0],0)
        self.assertEqual(t.monotone(self.data,0)[0],572)
        self.assertEqual(t.monotone(self.data,Q(809,4))[0],0)


if __name__=='__main__':
    unittest.main()
