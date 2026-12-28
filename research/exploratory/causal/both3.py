from probe import *
from scipy.optimize import minimize
def model(z,fre):
 X,Y=z[:2];t=np.cumsum(z[2:])
 d=X-(Y-X)/19
 w=weight(fre,t)*d
 Z=1+1j*freq*(np.array([X,Y])[:,None]-np.sum(w[::2,None]/(t[::2,None]+1j*freq),axis=0))
 Z2=1+1j*freq*(np.array([X-d,Y-d])[:,None]+np.sum(w[1::2,None]/(t[1::2,None]+1j*freq),axis=0))
 a,b=abs(Z),abs(Z2);g=np.amax((A-.0495)*np.maximum(a,b),axis=1);h=np.amin((A+.0495)*np.minimum(a,b),axis=1)
 return w,g,h,np.diff(np.angle(Z,deg=True),axis=0)[0]

for ff in [[.4],[.2,.4]]:
 f=np.array(ff)
 def fn(z):return model(z,f)[0][1::2].sum()
 def valid(z):
  w,g,h,lag=model(z,f)
  return np.r_[z[1]-1.2*z[0],5*z[0]-z[1],h-g]
 for a,b in [(7,35),(15,58),(10,35)]:
  z=np.array([a,b,.3,.5] if len(ff)==1 else [a,b,.01,.3,.4,2.])
  fit=minimize(fn,z,method='SLSQP',bounds=[(1e-6,100)]*2+[(.001,100)]*len(f)*2,constraints={'type':'ineq','fun':valid},options={'maxiter':350,'ftol':1e-10})
  w,g,h,lag=model(fit.x,f)
  print(f,fit.fun,fit.success,fit.x[:2],np.cumsum(fit.x[2:]),w,g,h,lag[[6,7]],min(valid(fit.x)))
