"""Offline F20 audit. Set F20_MIXED to replay the eight external measurements."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import os
from random import Random
import unittest

import adversary
import boxes
import illustrate
import audit
import bracket
import matching
from files import read


class Audit(unittest.TestCase):
    def test_boxes(self):
        self.assertEqual(boxes.verify(),(90,35))

    def test_graph(self):
        audit.run()
        rows=read('graph')
        self.assertEqual(rows[0]["deadline_extra_s"],"impossible")
        self.assertEqual(F(rows[1]["deadline_extra_s"]),F(375173,2165))

    def test_recurrence_without_optimization(self):
        rng=Random(300)
        for m in range(1,45):
            left=sorted((rng.randint(-1000,500) for _ in range(m)),reverse=True)
            right=sorted((rng.randint(-1000,500) for _ in range(m)),reverse=True)
            prev=sorted((rng.randint(-1000,500) for _ in range(m)),reverse=True)
            slow=[max(prev[i],max(min(prev[k],right[i]-left[k]) for k in range(i+1)))
                  for i in range(m)]
            self.assertEqual(audit.advance(prev,left,right),slow)
            self.assertEqual(sorted(slow,reverse=True),slow)

    def test_adversary(self):
        adversary.run()
        self.assertEqual([r["pairs"] for r in read("adversary")],["51","1"])

    def test_holdout_extremes(self):
        for r in audit.external():
            e,l=r["earlier_command_s"],r["later_command_s"]
            a,b=r["low_mAh"],r["high_mAh"]
            margin=r["stamp_margin_s"]
            for rate,drift in product((673.2,686.8),(-60,60)):
                self.assertGreater((19800-30-margin-e-drift)*rate/3600,b+32)
                self.assertLess((19800+30+margin-l-drift)*rate/3600,a-32)
            # Adjacent ticks need no longer ensure strict stamp ordering.
            self.assertLessEqual((19800-30-margin-e-1-60)*673.2/3600,b+32)
            self.assertGreaterEqual((19800+30+margin-l+1+60)*686.8/3600,a-32)

    def test_monotone_bracket(self):
        bracket.run()
        bad=[bracket.Stop("first",2,0,735,0),bracket.Stop("last",3,0,670,0)]
        with self.assertRaises(ValueError):
            bracket.bracket(bad)
        # Enumerate all possible discrete time choices and charge intervals
        # for two readings on either side, allowing one to straddle the age.
        for v,w in product(range(5),repeat=2):
            x=bracket.Stop("x",1,1,v,0)
            y=bracket.Stop("y",2,1,w,0)
            candidates=[]
            for a,b,z in product(range(5),range(2,7),range(5)):
                pts=((a,v),(b,w),(4,z))
                if all(t>s or g<=h for t,g in pts for s,h in pts):
                    candidates.append(z)
            bounds=bracket.bracket([x,y],age=2,mismatch=0,cap=4)
            self.assertEqual(bounds,(min(candidates),max(candidates)))


class Recovery(unittest.TestCase):
    def test_all(self):
        matching.run()
        illustrate.run()
        cases=read("cases")
        def pair(temp,method,label):
            return next(r for r in cases if int(r["temp"])==temp and
                        r["observer"]==method and r["max_index_gap"]==label
                        and float(r["tol_mV"])==2)
        same=pair(20,"rest","0")
        self.assertEqual(int(same["n"]),51)
        self.assertEqual(int(same["n_over64"]),51)
        self.assertGreater(float(same["lo"]),71)
        for method in ("loaded","curve_load"):
            z=pair(30,method,"free")
            self.assertEqual((z["i"],z["k"]),("27","29"))
            self.assertGreater(float(z["lo"]),115)
        self.assertLess(float(pair(30,"rest","0")["gap"]),41)

    def test_support_and_pulse_geometries(self):
        rows=read("totals")
        self.assertEqual(len(rows),8)
        self.assertEqual(sum(abs(float(r["one_s"])-float(r["table_mAh"]))<=5
                             for r in rows),7)
        self.assertEqual(sum(abs(float(r["mAh"])-float(r["table_mAh"]))<=5
                             for r in rows),0)
        for x in rows+read("windows"):
            lo,hi=(float(x[k]) for k in ("lo","hi"))
            self.assertTrue(all(lo<=float(x[k])<=hi for k in ("mAh","left","right")))
        for t,rows in matching.all_pairs().items():
            fn=lambda cell:next(int(r['pulses'])//3 for r in read("totals")
                                  if int(r["temp"])==t and int(r["cell"])==cell)
            self.assertEqual({(r.i,r.k) for r in rows},set(product(range(1,fn(1)+1),
                                                                range(1,fn(2)+1))))
            for r in rows:
                self.assertLessEqual(r.eta["rest"],r.eta["loaded"])
                self.assertLessEqual(r.eta["rest"],r.eta["curve"])
                self.assertLessEqual(r.eta["loaded"],r.eta["curve_load"])

    def test_known_pairs(self):
        rows=matching.all_pairs()
        for t in matching.TEMPS:
            for x in rows[t][::100]:
                self.assertLessEqual(x.qmin,x.q)
                self.assertLessEqual(x.q,x.qmax)
        self.assertAlmostEqual(matching.threshold(rows[30],"rest",100),.91554)
        self.assertAlmostEqual(matching.threshold(rows[30],"loaded",100),1.602195)

    @unittest.skipUnless(os.getenv("F20_MIXED"),"set F20_MIXED to replay source files")
    def test_source(self):
        import extract
        import numpy as np
        from scipy.io import loadmat
        directory=Path(os.environ["F20_MIXED"])
        extract.run(directory)
        # Independent charge and voltage calculation for the index-38 pair,
        # via run finding without any of the 3-pulse indexing code.
        rests=[]
        q=[]
        for c in (1,2):
            d=loadmat(directory/f"cell{c}20.mat")
            t,v,i=[d[k].ravel() for k in ("t","V","I")]
            on=np.flatnonzero((i[1:]<-1.4)&(i[1:]>-1.5)&(i[:-1]==0))+1
            a=on[37]
            b=a+np.argmax(i[a:]==0)
            k=b+np.argmax(i[b:]!=0)-1
            rests.append(np.interp(t[b]+np.arange(600),t,v))
            q.append(np.trapezoid(-i[k:],t[k:])/3.6)
        self.assertAlmostEqual(np.ptp(q),73.129922116,places=6)
        self.assertAlmostEqual(np.max(abs(rests[0]-rests[1]))*500,.381475,places=6)


if __name__=="__main__":
    unittest.main()
