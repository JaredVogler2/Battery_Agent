"""Offline checks for a bounded transfer test and selected prior work."""
import csv
import math
import os
from pathlib import Path
import random
import unittest
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import challenge
import evidence
import wang


class Evidence(unittest.TestCase):
    def test_artifacts(self):
        evidence.offline()
        challenge.check()
        wang.check()

    def test_trace_energy(self):
        # Integrate the same plotted lines by subtracting ∫q dV from q_end V_end.
        with wang.FILE.open() as f:
            all_points=list(csv.DictReader(f))
        for key,total,mean in [('plain',10*228/404,.53750),('pre',6.65,.47452)]:
            pts=[(float(k['axis_charge']),float(k['V'])) for k in all_points if k['line']==key]
            self.assertAlmostEqual(pts[-1][0],total)
            by_parts=total-math.fsum((v-u)*(q+p)/2 for (p,u),(q,v) in zip(pts,pts[1:]))
            self.assertAlmostEqual(by_parts/total,mean,places=5)

    def test_projection(self):
        z=next(challenge.evaluate(0))
        self.assertAlmostEqual(z['required_L'],z['equal_input_L']+z['rise'])
        self.assertAlmostEqual(z['required_L'],6.65-8*93/195+10*72/404)
        rng=random.Random(332)
        for row in challenge.metrics():
            if row['Li_basis']!='dense':
                continue
            t=row['pixel_allowance']
            if t==2:
                self.assertGreater(row['residual_min'],.20)
            elif t==4:
                self.assertLess(row['residual_min'],0)
            for _ in range(500):
                p,q,a,b,x,y,z=[rng.uniform(-t,t) for _ in range(7)]
                # Lithiation and delithiation share SI scale. The zero cancels.
                L=(6.65+(rng.uniform(-.005,.005) if t else 0)
                   +10*(975+a-903-b)/(404+p-q)
                   -8*(431+z-338-x)/(195+y-x))
                self.assertTrue(row['required_L_min']-1e-12<=L<=row['required_L_max']+1e-12)

    def test_effects(self):
        data=list(challenge.interaction())
        self.assertEqual(data[-1]['effect_mAh'],(1501-1410)-(1464-1465))
        self.assertLess(data[1]['display_high'],0)
        self.assertGreater(data[0]['display_low'],0)
        lo,hi=challenge.breakdown()
        self.assertLess(lo['stock_utilization_loss_pp'],.08)
        self.assertLess(hi['room_utilization_loss_pp'],.09)

    @unittest.skipUnless(os.environ.get('F17_WANG'),'source replay disabled')
    def test_external(self):
        folder=Path(os.environ['F17_WANG'])
        evidence.emit('papers','name bytes sha256 url',evidence.paper_rows(folder,False))
        self.assertEqual(wang.data(folder),wang.FILE.read_text())


if __name__=='__main__':
    unittest.main()
