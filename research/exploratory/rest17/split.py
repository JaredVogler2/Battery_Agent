from scipy.optimize import linprog
import numpy as np
ks=np.array([.084,.457,1.34])
for ks in (ks,np.geomspace(.03,15,180)):
 F=np.exp(-4*ks)-np.exp(-5*ks)
 def solve(ranges):
    z=np.concatenate([np.linspace(a,b,301) for a,b in ranges])
    G=np.exp((z[:,None]-4)*ks)-np.exp(-4*ks)
    A=np.c_[G,-G]
    res=linprog(np.r_[-F,F],A_ub=np.vstack([A,-A,np.ones(A.shape[1])]),b_ub=np.r_[z*0+.001,z*0,1])
    return res
 for l in [2.,2.06,2.10,2.2,2.4,2.5,2.8,3,3.5]:
    for width in [.01,.05,.1,.25]:
        h=min(l+width,4.)
        def get(lo,hi):return -solve([(lo,hi),(l,h)]).fun*1000+.5
        print(l,h,round(get(0,1.2),3),round(get(1.2,2.),3),round(get(2.,h),3))
 break
