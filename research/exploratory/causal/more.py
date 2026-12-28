from hunt import *
from scipy.optimize import minimize
def compute(z,e,r=20.):
 x,g,h=z[:3];p,w=z[3:].reshape(-1,2).T
 Z0=(w[:,None]/(p[:,None]+1j*freq)).sum(0)
 d=abs(1+1j*freq*(np.array([x,x*r])[:,None]+Z0))
 dif=A-np.array([g,h])[:,None]/d
 return np.r_[e-dif.flatten(),e+dif.flatten()]
for e in [.03,.05,.075,.10]:
 x,t,w=np.fromstring(open('hunt.log').readlines()[[.03,.05,.075,.10].index(e)*3].split('[')[1].split(']')[0],sep=' ')
 out=np.array([x,1.,1.,t,w])
 for i in range(3):
  best=1e3
  for j in np.geomspace(.001,400.,9):
   z=np.r_[out,j,.000001]
   fit=minimize(lambda v:sum(v[4::2]),z,method='SLSQP',constraints={'type':'ineq','fun':lambda v:compute(v,e)},bounds=[(1e-9,None)]*len(z),options={'ftol':1e-11,'maxiter':500})
   if min(compute(fit.x,e))>-1e-7 and fit.fun<best:best=fit.fun; res=fit.x
  out=res
  print(e,best,np.round(out,8),flush=True)

