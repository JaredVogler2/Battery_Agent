"""Reproduce the author-figure envelope and challenge the arithmetic."""
import csv
from math import fsum
import os
from pathlib import Path
from random import Random
import unittest

import read
import balance as b


class TraceTests(unittest.TestCase):
    def test_envelopes(self):
        for r,s,table,g,vals in b.curves():
            self.assertLess(abs(table-g),7)
            self.assertTrue(all(895<=low<=high<=1610 for _,low,high in vals))
            self.assertLessEqual(vals[-1][1],901)
            raw=b.integrate((r,s,table,g,vals),b.SETTINGS[0])
            self.assertAlmostEqual(raw.inverse(raw.qlo,True),g)
            self.assertAlmostEqual(raw.inverse(raw.qhi,False),g)
            self.assertLess(raw.qlo,raw.qhi)
            qmax=fsum(min(5,g-x)*1000/lo for x,lo,_ in vals)
            self.assertAlmostEqual(raw.qhi,qmax)

    def test_corners(self):
        rng=Random(943)
        for source in b.curves():
            for sc in b.SETTINGS:
                y=b.integrate(source,sc)
                for _ in range(5):
                    energy=rng.uniform(y.elo,y.ehi)
                    q=0
                    for x,z,lo,hi in y.envelopes:
                        if x>=energy:
                            break
                        q+=(min(z,energy)-x)*1000/rng.uniform(lo,hi)
                    self.assertLessEqual(y.qlo-1e-8,q)
                    self.assertLessEqual(q,y.qhi+1e-8)
                    self.assertLessEqual(y.inverse(q,False),energy+1e-8)
                    self.assertLessEqual(energy-1e-8,y.inverse(q,True))

    def test_timing(self):
        for q in b.curves():
            t=b.integrate(q,b.SETTINGS[3])
            if not t.pulse:
                continue
            for w in (t.elo,t.ehi,q[3]):
                on=w/40*3600
                rests=max(0,b.ceil(on/t.pulse)-1)
                stop=(on+rests*t.pulse*t.ratio)/3600
                self.assertTrue(t.tlo-1e-8<=stop<=t.thi+1e-8)

    def test_tail(self):
        for sc,bound in zip(b.SETTINGS,(.727,.709,.672,.585,.440,.088)):
            ts=[b.integrate(q,sc) for q in b.curves()]
            parts=[b.comparison(ts[-1],t) for t in ts[-4:-1]]
            self.assertTrue(all(row[2]>0 for row in parts))
            self.assertAlmostEqual(min(row[8] for row in parts),bound,delta=.001)
            for row in parts:
                self.assertAlmostEqual(row[0]-row[6],row[10],delta=row[1]-row[0]+1e-6)
        self.assertLess(min(row[8] for row in parts),.1)

    def test_inversion(self):
        data=[b.integrate(q,b.SETTINGS[3]) for q in b.curves()]
        neg=[r for r in b.violations(data) if r[0]=="2-steady" and r[1]=="4-0.5s"][0]
        self.assertAlmostEqual(neg[4],8.910958,5)
        self.assertLess(neg[5],.0075)
        self.assertGreater(neg[2],70)

    def test_replay(self):
        import chart
        b.verify()
        self.assertEqual((b.HERE/"charge.svg").read_text(),chart.render())

    @unittest.skipUnless(os.getenv("ALKALINE_PDF"),"Needs author manuscript")
    def test_drawing(self):
        read.verify(Path(os.environ["ALKALINE_PDF"]))


if __name__=="__main__":
    unittest.main()
