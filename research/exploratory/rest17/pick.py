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
 for ranges in [[(0,1.2),(2,2.1)],[(0,1.2),(2.1,2.2)],[(0,1.2),(2.2,2.3)],[(1.2,2.3)],[(1.2,2.4)],[(1.2,1.8),(2.3,2.4)],[(1.8,2.4)]]:
    r=solve(ranges)
    print(ranges,-r.fun*1000+.5,np.diff(r.x.reshape(2,-1),axis=0)[0]*(-1))
 break
