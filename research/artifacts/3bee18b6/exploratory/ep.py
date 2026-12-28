from ff import *
from scipy.optimize import brentq
def solve(dt=81,G=5,tol=1,nn=1050,b0=False):
 u=t-(G==1)
 time=dt/60-(G==1)
 rates=np.geomspace(.04,55,nn)
 rates=np.r_[rates,np.inf]
 def basis(tm):
  v=gammainc(G,np.outer(tm,rates[:-1]))
  return np.column_stack((v, np.ones(len(v))))
 a=basis(u);x=basis([time])[0];s=-1 if G!=1 else 1
 A=np.vstack([a,-a,np.ones(len(x))])
 b=np.r_[y+tol,tol-y,100]
 r=linprog(s*x,A,b,options={'dual_feasibility_tolerance':1e-9,'primal_feasibility_tolerance':1e-9})
 if not r.success:print(r.message);return
 L=r.ineqlin.marginals; m=L[:6]-L[6:-1]; w=np.r_[-m,s]; xs=np.r_[u,time]
 ids=r.x>1e-7
 print(dt,G,tol,s*r.fun,rates[ids],r.x[ids],m,L[-1])
 j=xs.argsort();j=j[(xs[j]>0)&(w[j]!=0)]
 changes=sum(np.diff(np.sign(w[j]))!=0)
 d=lambda x:sum(w[j]*xs[j]**G*np.exp(-x*(xs[j]-min(xs[j]))))
 grid=np.geomspace(.00001,300,700)
 roots=[brentq(d,i,jj) for i,jj in zip(grid,grid[1:]) if d(i)*d(jj)<0]
 print(changes,len(roots),roots)
if __name__=='__main__':
 for tol in [1,1.25,1.5,2]:
  for G in [1,5]: solve(81,G,tol)
