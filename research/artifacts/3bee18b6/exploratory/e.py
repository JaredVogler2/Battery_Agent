import numpy as np
from scipy.special import gammainc
from scipy.optimize import linprog
t=np.array([1,2,4,6,12,24])
y=(551.5-np.array([502,371.5,308.5,252.5,168.5,130.5]))/4.32
k=np.geomspace(.001,10000,7000)
def fit(m,f,G=5,tol=1,pr=False):
 a=f(t);x=f([m/60])[:,0]
 A=np.vstack([a.T,-a.T,np.ones(len(a))])
 b=np.r_[y+tol,tol-y,100]
 out=[]
 for s in (1,-1):
  r=linprog(s*x,A,b)
  if r.success:
   out.append(round(s*r.fun,6))
   if pr:
    ids=np.where(r.x>1e-4)[0];print(k[ids],r.x[ids],a.T@r.x,r.ineqlin.marginals.round(6))
  else:out.append(None)
 return out
f=lambda ts:gammainc(5,np.outer(k,ts))
if __name__=='__main__':
 print(y)
 for m in [20,30,40,45,47,48,49,50,51,53,55,57,59,60,65,70,75,80,90,100]:
  print(m,fit(m,f,pr=(m==50)),fit(m,lambda ts:1-np.exp(-np.outer(k,np.maximum(np.array(ts)-51/60,0)))),fit(m,lambda ts:1-np.exp(-np.outer(k,np.maximum(np.array(ts)-.999,0)))))
