"""Run offline from this directory. F16_PACK selects a full local raw replay."""
import os
import unittest
from itertools import product
from pathlib import Path
from hashlib import sha256
from statistics import mean

import study
from study import read,HERE,BLOCKS,digest,clocks,label
import common
import figure
import score
import pulse_check
import integrity
import reserve_analysis as ra
from reserve_analysis import ROOT,BLOCKS2


class Protocol(unittest.TestCase):
    def test_freeze(self):
        book=(HERE/"SEAL.md").read_text()
        for name in ("PLAN.md","../instrument.py","study.py","raw.py","seal.csv",
                     "score.py","RESERVE.md","mask.py","reserve_analysis.py",
                     "integrity.py","pulse_check.py","reserve/seal.csv"):
            self.assertIn(digest(HERE/name),book)
        previous=(HERE/"score.py").read_bytes().replace(b">1e-3",b">1e-4")
        self.assertIn(sha256(previous).hexdigest(),book)
        self.assertEqual(digest(HERE/"PLAN.md"),study.PLAN)
        self.assertEqual(digest(HERE/"RESERVE.md"),ra.PLAN2)
        self.assertEqual(digest(HERE.parent/"instrument.py"),study.ORIGINAL)
        for root,blocks in ((HERE,BLOCKS),(ROOT,BLOCKS2)):
            self.assertEqual(len(read("sources",root)),46)
            self.assertEqual(len(read("predictions",root)),132)
            self.assertEqual(len(read("literal",root)),132)
            self.assertEqual({int(r["cycle"]) for r in read("sources",root)[2:]},
                             {a+j for a in blocks for j in range(4)})
            self.assertEqual({r["name"] for r in read("seal",root)},
                             {"sources.csv","predictions.csv","literal.csv"})
        self.assertEqual(len({i+k for i in (*BLOCKS,*BLOCKS2) for k in range(4)}),88)

    def test_reconstruct_all_scores(self):
        score.run()
        ra.run()
        pulse_check.run()
        integrity.run()
        common.run()
        figure.run()

    def test_oracle_and_reserve(self):
        r=common.summary([2,-5,1],[3,0,1])
        self.assertAlmostEqual(r["additive_floor"],5/3)
        self.assertAlmostEqual(r["common_floor"],7/3)
        tables=read("comparison",ROOT)
        for mode,n,mae in (("C",33,3.332),("W",28,1.899),("C_to_W",32,30.381)):
            by={r["method"]:r for r in tables if r["grid"]=="0" and r["mode"]==mode}
            self.assertEqual(int(by["balance"]["n"]),n)
            self.assertAlmostEqual(float(by["balance"]["mae"]),mae,places=3)
            self.assertEqual(float(by["balance"]["mae"])<float(by["third"]["mae"]),
                             mode!="C_to_W")
            self.assertEqual(float(by["peers_fill"]["mae"])<float(by["straight"]["mae"]),
                             mode!="C")

    def test_sign_and_scale(self):
        # Equal accessible charge 1,440 mAh. The second leg is 72 mAh shorter
        # in nominal service and has exactly that much extra measured delivery.
        g=clocks(720,2.,1.9,7.5,7.2,2.2,2.1)
        t=label(1440,1440,1440,1368,7.5,7.2)
        self.assertAlmostEqual(g["two_voltage"],10.)
        self.assertAlmostEqual(t,g["two_voltage"])
        swapped=clocks(720,1.9,2.,7.2,7.5,2.1,2.2)
        for name in swapped:
            self.assertAlmostEqual(g[name],-swapped[name])
        self.assertEqual(study.statistics([10,-11,0],[9,11,10])["miss10"],2)
        self.assertEqual(study.statistics([10,-11,0],[9,11,10])["false10"],1)

    def test_unmasked_targets(self):
        legs=read("legs",ROOT)
        for grid in ra.GRIDS:
            values=[r for r in legs if int(r["grid"])==grid]
            self.assertEqual(len(values)%2,0)
            for a,b in zip(values[::2],values[1::2],strict=True):
                self.assertEqual(score.key(a),score.key(b))
                self.assertEqual((a["leg"],b["leg"]),("1","2"))
                for r in (a,b):
                    self.assertAlmostEqual(float(r["balance"]),
                        3*float(r["third"])-2*float(r["peers"]),places=6)
        self.assertEqual([(score.key(r),r["observed"])for r in legs if r["grid"]=="0"],
                         [(score.key(r),r["observed"])for r in legs if r["grid"]=="32"])

    def test_initial_negative_result(self):
        rows=[r for r in read("scores") if r["primary"]=="1"]
        for mode,n,expected in (("C",30,4.470287838),("W",24,58.122371753)):
            by={r["method"]:r for r in rows if r["mode"]==mode}
            x=by["two_voltage"]
            self.assertEqual(int(x["n"]),n)
            self.assertAlmostEqual(float(x["mae"]),expected,places=6)
            self.assertGreater(float(x["mae"]),float(by["zero"]["mae"]))
        self.assertEqual(len(read("pulse")),9)
        self.assertEqual(sum(abs(float(r["two_voltage"]))>=10 for r in read("pulse")),9)


class MeterUncertainty(unittest.TestCase):
    def test_sharp_segment_by_enumeration(self):
        # For integer eta and delta an optimum is at integer currents.
        # Enumerate all branch errors and require feasible total correction.
        for eta in range(5):
            for k in range(-4*eta-1,4*eta+2):
                values=[x-(x+y+z)/3 for x,y,z in product(range(-eta,eta+1),repeat=3)
                        if abs(x+y+z-k)<=eta]
                c=integrity.correction(k,eta)
                if values:
                    self.assertAlmostEqual(min(values),c[0])
                    self.assertAlmostEqual(max(values),c[1])
                else:
                    self.assertIsNone(c)

    def test_inversion(self):
        # Zero KCL discrepancy, 4 V both legs. Maximum movement 2 eta/3.
        floor,null=integrity.limits(10,[0,0],[.25,.25])
        self.assertEqual(floor,0)
        self.assertAlmostEqual(null,15)
        for root in (HERE,ROOT):
            for r in read("integrity",root):
                self.assertGreaterEqual(float(r["slack"]),0)
                self.assertLessEqual(float(r["lo_plus10"]),float(r["share"]))
                self.assertLessEqual(float(r["share"]),float(r["hi_plus10"]))

    def test_robust_ranking(self):
        for a,b,g,w in product((-3,2),(0,4),(-2,1,7),(0,.5,2.4,8)):
            d=ra.worst_gap(a,b,g,w)
            v=[g-w+i*w/50 for i in range(101)]
            self.assertAlmostEqual(d,max(abs(a-t)-abs(b-t) for t in v))


@unittest.skipUnless(os.getenv("F16_PACK"),"set F16_PACK for optional local CORA replay")
class Raw(unittest.TestCase):
    def test_raw(self):
        import raw,mask
        cache=Path(os.environ["F16_PACK"])
        for meter in (False,True):
            raw.run(cache,meter)
            mask.run(cache,meter)
        pulse_check.run(cache)

    def test_separate_charge_integral(self):
        # Baseline-free independent integration of a capacity discharge.
        # Full-stage Q, carrier Q, and the primary fill all use the correct
        # P2 meter. Pulse rows are indexed from 1, arrays from 0.
        import raw
        import numpy as np
        record=next(r for r in read("sources",ROOT) if r["cycle"]=="203")
        t,v,z=raw.raw_file(Path(os.environ["F16_PACK"])/record["filename"],203,False,True)
        expected=next(r for r in read("legs",ROOT) if
                      (r["mode"],r["block"],r["grid"],r["branch"],r["leg"])
                      ==("C_full","203","0","2","1"))
        idx=list(range(0,len(t),64))
        if idx[-1]!=len(t)-1:
            idx.append(len(t)-1)
        baseline=(z[1]+z[3])/2
        residual=z[2]-baseline
        # The integral of a linear interpolant is its coarse trapezoid.
        q=np.trapezoid(z[2],t)/3600
        charge=np.trapezoid(baseline,t)/3600
        delta=np.trapezoid(residual[idx],t[idx])/3600
        self.assertAlmostEqual(q,float(expected["observed"]),places=6)
        self.assertAlmostEqual(charge+delta,float(expected["peers_fill"]),places=6)
        self.assertAlmostEqual(np.trapezoid(z[0]-z[1]-z[3],t)/3600,
                               float(expected["balance"]),places=6)

    def test_interpolation_and_sparse(self):
        import raw,mask
        import numpy as np
        # Continuous 4.2 to 3.2 V sweep in 9,000 s.
        t=np.arange(9001.)
        v=4.2-t/9000
        x=raw.profile(t,v,np.array([640+0*t]))
        for mode in ("C","W","C_to_W"):
            count,r=raw.aggregate(x,x,mode)
            self.assertIsNotNone(r)
            self.assertAlmostEqual(r[0][0,0],1.25)
            self.assertAlmostEqual(r[0][0,2],800.)
        peer=1100*np.sin(.12*t)
        own=peer+20+t*.001
        for phase in ra.GRIDS:
            idx=mask.schedule(len(t),phase)
            base=mask.blind(3*peer,peer,peer)
            est=mask.sampled(t,base,idx,own[idx])
            for method in ra.PLUS:
                self.assertTrue(np.array_equal(est[method][idx],own[idx]))
            self.assertTrue(np.allclose(est["peers_fill"],own))
            self.assertGreater(np.max(abs(est["straight"]-own)),100)
            shifted=mask.sampled(t,mask.blind(3*peer+127,peer-53,peer+23),
                                 idx,own[idx]+38)
            for method in ("peers_fill","balance_fill","third_fill","straight"):
                self.assertTrue(np.allclose(shifted[method]-est[method],38.))


if __name__=="__main__":
    unittest.main()
