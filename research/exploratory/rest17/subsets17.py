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
 for x in [1.,1.2,1.3,1.5]:
    for sets in ([(0,x),(2,2.07)],[(x,2.07)]):
        r=solve(sets)
        print(sets, -r.fun*1000+.5,[(round(k,4),round(w,7)) for k,w in zip(ks,np.diff(r.x.reshape(2,-1),axis=0)[0]*(-1)) if abs(w)>1e-6])
