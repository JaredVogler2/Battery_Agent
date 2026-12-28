import numpy as np
from scipy.optimize import linprog
def solve(u,budget=2.5):
    u=np.array(u)
    n=len(u)
    x=np.geomspace(1e-5,1e5,1200)[:,None]
    coef=np.hstack([x/(x*x+u*u),u/(x*x+u*u)])*(x/-np.expm1(-x))
    mat=np.hstack([coef,-coef])
    A=np.vstack([np.column_stack([s*mat,-np.ones(len(x))]) for s in (1,-1)]+[np.r_[np.ones(4*n),0]])
    b=np.repeat([1,-1,budget],[len(x),len(x),1])
    c=np.zeros(4*n+1); c[-1]=1
    E=np.vstack([np.r_[np.ones(n),np.zeros(n)],np.r_[np.zeros(n),1/u],np.r_[np.zeros(n),u]])
    r=linprog(c,A,b,np.column_stack([E,-E,[0,0,0]]),[1,1,0],options={'primal_feasibility_tolerance':1e-9,'dual_feasibility_tolerance':1e-9})
    if not r.success:return np.inf,None
    return r.fun,r.x[:2*n]-r.x[2*n:-1]
def pick(f,time,target):
    u=f*time*(2*np.pi)
    return np.array([np.argmin(np.abs(np.log(u/a))) for a in target])
if __name__=='__main__':
 for u in [[1,3],[.4,1.5,4],[.7,1.6,4,10],[.6,1.6,3.7,7.3],[.65,1.5,3.,5,9],[1.,2,3.,4.5,7,11],[.2,.5,1,2,3,5,6.5,9]]:
  print(u)
  for b in [2,2.5,3,4]:
   d,w=solve(u,b);print(b,round(d*100,5),np.round(w,3) if w is not None and b==2.5 else '')

