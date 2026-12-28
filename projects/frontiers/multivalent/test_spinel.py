"""F03 offline tests. Optional source replay with ION_DATA_DIR."""
import csv
from fractions import Fraction as Q
import os
from pathlib import Path
import unittest

import spinel as s


class Spinel(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with (s.HERE / 'inputs.csv').open() as stream:
            cls.rows = list(csv.DictReader(stream))
        cls.y = s.table(cls.rows, 'target_meV')
        cls.m = s.table(cls.rows, 'relaxed_meV')

    def test_controls(self):
        self.assertEqual(len(self.rows), 17)
        self.assertEqual(s.complete(self.rows), ['Co','Cr'])
        self.assertEqual(len({r['jid'] for r in self.rows}), 17)
        self.assertEqual(len({r['sheet_row'] for r in self.rows}), 17)

    def test_pairwise_equality_and_sharpness(self):
        for g in (Q(0), Q(1,2), Q(1)):
            differences = {k: self.y[k]-g*self.m[k] for k in self.y}
            radius, fit = s.minimax(differences, s.IONS)
            self.assertEqual(radius, (Q(791)+376*g)/8)
            self.assertEqual(max(abs(fit[k]-differences[k]) for k in fit), radius)
            # A common Co-versus-Cr change allows a host plus ion decomposition.
            self.assertEqual(len({s.contrast(fit, i) for i in s.IONS}), 1)

    def test_pairwise_offsets_cancel(self):
        data = {(i,h,n): v+13*n*(i=='Ca')-37*n*(h=='Co')+91*(i=='Zn' and h=='Cr')
                for (i,h,n),v in self.y.items()}
        self.assertEqual(s.minimax(data,s.IONS)[0], Q(791,8))

    def test_negative_cycle(self):
        with self.assertRaisesRegex(ValueError, 'Negative cycle'):
            s.extension(self.rows, Q(1), Q(1167,8)-Q(1,1000))

    def test_independent_sparse_lp(self):
        # Fit original labels directly with unconstrained pair effects.
        import numpy as np
        from scipy.optimize import linprog
        x = np.array([[int((r['ion'],r['host'])==(i,h))
                       for i in s.IONS for h in ('Co','Cr','Ni')] +
                      [int(r['ion']==i and r['n']=='7') for i in s.IONS] +
                      [int(r['host']==h and r['n']=='7') for h in ('Co','Cr','Ni')]
                      for r in self.rows])
        A = np.c_[np.vstack((x,-x)), -np.ones(2*len(self.rows))]
        for g in (Q(0), Q(1,2), Q(1)):
            y = np.array([int(r['target_meV']) - float(g)*int(r['relaxed_meV']) for r in self.rows])
            out = linprog([0]*x.shape[1]+[1], A_ub=A, b_ub=np.r_[y,-y], bounds=(None,None))
            self.assertTrue(out.success)
            self.assertEqual(out.fun, float((Q(791)+376*g)/8))
            missing = x[0]*0
            missing[5] = missing[10] = missing[14] = 1
            limits = []
            for sign in (1,-1):
                result = linprog(sign*missing, A_ub=A[:,:-1], b_ub=np.r_[y,-y]+out.fun,
                                 bounds=(None,None))
                self.assertTrue(result.success)
                limits.append(sign*(result.fun-out.fun))
            self.assertEqual(tuple(limits), s.extension(self.rows,g,Q(out.fun)))

    def test_hop_rankings(self):
        ranks = {(r['host'],r['n']):r['guaranteed_faster'] for r in s.rankings(self.rows)
                 if (r['temperature_K'],r['prefactor_ratio_cap'],r['per_label_error_meV'])
                 == (298.15,10,50)}
        self.assertEqual(ranks, {('Co',1):'Ca',('Co',7):'Mg',('Cr',1):'unknown',('Cr',7):'Ca'})

    def test_stored_tables(self):
        s.verify()

    @unittest.skipUnless(os.getenv('ION_DATA_DIR'), 'raw files not provided')
    def test_sources(self):
        s.verify(Path(os.environ['ION_DATA_DIR']))


if __name__ == '__main__':
    unittest.main()
