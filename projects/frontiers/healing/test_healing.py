import csv
import os
from pathlib import Path
import unittest

from scipy.optimize import linprog
import healing as h


class Tests(unittest.TestCase):
    def setUp(self):
        self.points = list(csv.DictReader((h.HERE/'pixels.csv').read_text().splitlines()))
        self.rows = list(h.report(self.points))

    def test_tables(self):
        h.run()
        self.assertEqual(len(self.points),20)
        self.assertEqual(min(self.rows,key=lambda r:r['nuisance_break_ind'])['cycle'],100)
        self.assertGreater(min(r['dry_ratio_floor'] for r in self.rows),1.19)
        self.assertGreater(min(r['gain_ind_1000'] for r in self.rows),38)
        self.assertLess(max(r['gain_ind_1500'] for r in self.rows),0)

    def test_mass_balance_lp(self):
        for row in self.rows:
            a,b = .70*row['high10'],.55*row['low25']
            for cap in (0,500,1000,1500,2000,5000,12000):
                for mode,bound in enumerate(h.contribution_bounds(a/.70,b/.55,cap)):
                    # Silicon in each sample plus SHC, CNT and PVP in each.
                    eq = [[.70,0,.10,.12,.08,0,0,0],[0,.55,0,0,0,.25,.12,.08]]
                    if mode:
                        for k in range(2,5):
                            eq.append([int(i==k)-int(i==k+3) for i in range(8)])
                    r=linprog([-1,1]+[0]*6,A_eq=eq,b_eq=[a,b]+[0]*(len(eq)-2),
                              bounds=[(0,None)]*2+[(0,cap)]*6)
                    self.assertTrue(r.success)
                    self.assertAlmostEqual(r.fun,bound,places=7)

    def test_fading_only(self):
        # Nonincreasing capacity requires no previously lost silicon to return.
        for k in ('apparent10','apparent25'):
            y = [r[k] for r in self.rows]
            self.assertEqual(y,sorted(y,reverse=True))

    def test_breakpoint(self):
        for r in self.rows:
            self.assertAlmostEqual(h.contribution_bounds(r['high10'],r['low25'],
                                                        r['nuisance_break_ind'])[0],0)

    @unittest.skipUnless(os.getenv('YUCA_SOURCE'),'original figure and study required')
    def test_source(self):
        h.run(Path(os.environ['YUCA_SOURCE']))


if __name__=='__main__':
    unittest.main()
