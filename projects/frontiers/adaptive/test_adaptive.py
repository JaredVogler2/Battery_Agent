from fractions import Fraction as Q
from pathlib import Path
import unittest
import os

import numpy as np
from scipy.optimize import linprog
from scipy.special import gammainc
import recovery as rec
import onset
import stages


def grid(matrix,y,budget=None):
    count = matrix.shape[1]
    A=np.c_[np.r_[matrix,-matrix],-np.ones(2*len(y))]
    b=np.r_[y,-y]
    if budget is not None:
        A=np.vstack((A,[1]*count+[0]))
        b=np.r_[b,budget]
    sol=linprog([0]*count+[1],A_ub=A,b_ub=b)
    if not sol.success:
        raise ArithmeticError(sol.message)
    return sol.fun


class Checks(unittest.TestCase):
    def setUp(self):
        self.obs=rec.observations()
        self.t=np.array(rec.HOURS,dtype=float)[:,None]
        self.y=np.array(list(self.obs.values()),float)

    def test_stored(self):
        rec.run()
        onset.run()
        stages.run()

    def test_reference(self):
        for pct,mah,overlap in [(1,.5,False),(2,1,False),(4,2,True)]:
            v=rec.scales(self.obs,pct,mah)
            self.assertEqual(max(a for t,a,b in v)<=min(b for t,a,b in v),overlap)

    def test_grid_against_proof(self):
        for name,(ts,*_) in rec.MODEL.items():
            lo,hi,w=rec.certify(name,self.obs)
            q=rec.TEXT if name=='article_common' else [self.obs[t] for t in ts]
            vals=np.array(q,float)
            fit=grid(1-np.linspace(0,1,5001)**np.array(ts)[:,None],vals)
            self.assertTrue(float(lo)-1e-6<fit<float(hi)+.0001)
            self.assertEqual(sum(map(abs,w)),1)

    def test_latest_onset(self):
        for m in onset.CASES:
            lo,hi,fit,weights,fee=onset.certify(m,self.obs)
            mat=1-np.linspace(0,1,5001)**(self.t-m/60)
            value=grid(mat,self.y,100)
            self.assertLess(abs(float(lo)-value),.0001)
            self.assertEqual(sum(map(abs,weights)),1)
            self.assertGreater(fee,0)
        self.assertTrue(onset.certify(50,self.obs)[0]>1>onset.certify(51,self.obs)[1])

    def test_screen(self):
        rates=np.geomspace(.001,80,2500)
        best=grid(np.c_[np.ones(6),gammainc(4,self.t*rates)],self.y)
        self.assertTrue(1.73<float(stages.prove_four(self.obs))<best<1.75)
        mat=gammainc(5,self.t*np.array(stages.RATES,float))
        feasible=mat@np.array(stages.MASSES,float)
        self.assertLess(np.max(abs(feasible-self.y)),.924)
        for y,t in zip(feasible,rec.HOURS):
            self.assertAlmostEqual(y,float(stages.five(t)[0]),places=10)

    def test_clock_origin(self):
        mat=1-np.linspace(0,1,2001)**np.array([0,2,4,6,12,24])[:,None]
        self.assertLess(grid(np.c_[mat,np.ones(6)],self.y,100),1)
        shifted=self.t.ravel()-1
        alt=99.993445-69.229890*.85322489**shifted-19.305222*np.exp(-6*shifted)
        self.assertLess(max(abs(alt-self.y)),.8)

    @unittest.skipUnless(os.getenv('LAN_SOURCE'),'supply Lan article and supplement')
    def test_original(self):
        rec.run(Path(os.environ['LAN_SOURCE']))


if __name__=='__main__':
    unittest.main()
