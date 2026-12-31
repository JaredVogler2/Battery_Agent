"""Offline consistency tests, without importing CHGNet, ASE or CP2K."""
import csv
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import model_audit as m
from enumerate_relaxed import queue
from orbit import classes, known, representative
from relax import CANDIDATES, lift


class Models(unittest.TestCase):
    def test_coverage(self):
        self.assertEqual(m.NEAR, {17, 19, 23, 27, 28, 33, 34, 35, 44})
        for w, n in ((True, 277), (False, 38)):
            self.assertEqual(len(classes(w)), n)
            for k, v in [('near', 'far'), ('plane', 'other')]:
                self.assertEqual(representative(CANDIDATES[k], w) ==
                                 representative(CANDIDATES[v], w), not w)
        for key in m.WEIGHTS:
            jobs = list(queue(key))
            self.assertEqual(len(jobs), 295)
            self.assertEqual(set(jobs), {(w, p) for w in (False, True)
                                         for p in classes(w) if p not in known(w)})
        self.assertEqual(lift('near', 3), (85, 87))
        self.assertEqual(lift('far', 3), (94, 96))
        self.assertEqual(lift('plane', 3), (58, 76))
        self.assertEqual(lift('other', 3), (59, 77))

    def test_original_outputs(self):
        logs, tests, pairs, classes_out = m.primary()
        self.assertEqual(len(logs)-1, 72)
        self.assertEqual(len(pairs)-1, 2*496)
        self.assertEqual(len(classes_out)-1, 2*3*6)
        for key in m.WEIGHTS:
            primary = [r for r in tests[1:] if r[0] == key and r[2] == 'final']
            self.assertEqual(len(primary), 4)
            for r in primary:
                self.assertTrue(-.54 < r[9] < -.20)
                self.assertLess(abs(r[8]), .0001)
                self.assertAlmostEqual(r[10]-r[11], r[9], places=7)
            rows = [r for r in pairs[1:] if r[0] == key]
            self.assertTrue(all(r[10] < 0 and r[-1] > 0 for r in rows))
            self.assertEqual(min(rows, key=lambda r: r[9])[2:4], (34, 44))
            self.assertEqual(min(rows, key=lambda r: r[10])[2:4], (19, 23))
            for col in [9, 10]:
                gap = min(r[col] for r in rows if r[5] < 2)-max(r[col] for r in rows if r[5] == 2)
                self.assertGreater(gap, .014 if col == 9 else .14)

    def test_constant_energy_shifts(self):
        # Relaxed or fixed, independent reference energies per species cancel.
        vals = m.read_fixed('r2scan')
        other = {p: (h-5.1+len(p)*2.6, w+1.8+len(p)*2.6) for p, (h, w) in vals.items()}
        for p in m.ALL:
            self.assertAlmostEqual(m.shift(vals, p), m.shift(other, p), places=9)
            if len(p) == 2:
                for system in (False, True):
                    self.assertAlmostEqual(m.interaction(vals, p, system),
                                           m.interaction(other, p, system), places=9)

    def test_fail_on_mislabelled_geometry_or_unfinished_fit(self):
        name = 'mp-2-W-near'
        with TemporaryDirectory() as temp:
            tmp = Path(temp)
            for ext in ('.csv', '.xyz'):
                (tmp/(name+ext)).write_bytes((m.HERE/'opt'/(name+ext)).read_bytes())
            with self.assertRaises(ValueError):
                m.read_run(tmp, name, (31, 32), 2, True)
            with self.assertRaises(ValueError):
                m.read_run(tmp, name, (27, 28), 2, False)
            with self.assertRaises(ValueError):
                m.read_run(tmp, name, (27, 28), 2, True, tol=1e-6)
            path = tmp/(name+'.csv')
            with path.open() as f:
                lines = list(csv.reader(f))
            lines[-1][1] = 'nan'
            with path.open('w', newline='') as f:
                csv.writer(f).writerows(lines)
            with self.assertRaises(ValueError):
                m.read_run(tmp, name, (27, 28), 2, True)


if __name__ == '__main__':
    unittest.main()
