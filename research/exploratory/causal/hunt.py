from probe import *
from scipy.optimize import differential_evolution as de
j=7
def score(params,r=20.):
 R,t,w = np.exp(params)
 Z=1+1j*freq[None,:]*(np.array([R,R*r])[:,None]+w/(t+1j*freq))
 d=np.abs(Z)
 h=A*d
 e=np.max((h[:,:,None]-h[:,None,:])/(d[:,:,None]+d[:,None,:]),axis=(1,2))
 lag=np.angle(Z,deg=True)
 return e,lag[1]-lag[0]
def hunt(e=.05,angle=90.,r=20.):
 def fun(p):
  x,y=score(p,r)
  return p[-1]+2000*max(0,max(x)-e)+5*max(0,y[j]-angle)
 v=de(fun,[(-5,3),(-4,8),(-3,10)],tol=1.e-8,popsize=12,maxiter=300,seed=43)
 err,lag=score(v.x,r)
 print(e,angle,r,np.exp(v.x),err,lag[[5,6,7,8]],flush=True)
if __name__=='__main__':
 for e in [.03,.05,.075,.10]:
  for angle in [90.,41.65,20.]:
   hunt(e,angle)

