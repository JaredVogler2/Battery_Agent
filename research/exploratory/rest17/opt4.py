from scipy.optimize import root
import numpy as np
from numpy import exp
def eq(v,z=2.3):
    x,y,c,d,e,a,b,k,t,risk,p,r,s=v
    K=np.array([a,b,k,t])
    h=np.array([p,-r,s,-(1-p-r-s)])
    B=np.array([4,5,4-x,4-y,4-z])
    W=np.array([1+c-d+e,-1,-c,d,-e])
    R=exp(-np.outer(K,B))
    val=h@R
    return np.r_[R@W-risk*np.array([1,-1,1,-1]),R@(B*W),(val[2:]-val[0])-[.001,0,.001],((h*K)@R)[2:4]]
guess=[.64,1.6,3.3,.9,.24,.08,.45,1.3,2.5,.002,.37,.28,.3]
for zz in (2.3,2.15,2.1):
 r=root(eq,guess,args=(zz,),tol=1e-12)
 print(r.success,np.max(abs(r.fun)),r.x)
 print('loss',r.x[9]*1000+r.x[2]+r.x[4]+.5)
