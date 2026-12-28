from probe import *
from scipy.optimize import minimize
def model(z,fre):
 X,Y=z[:2];t=z[2:]
 d=X-(Y-X)/19
 w=weight(fre,t)*d
 Z=1+1j*freq*(np.array([X,Y])[:,None]-np.sum(w[::2,None]/(t[::2,None]+1j*freq),axis=0))
 a=abs(Z);g=np.amax((A-.0499)*a,axis=1);h=np.amin((A+.0499)*a,axis=1)
 return w,g,h,np.diff(np.angle(Z,deg=True),axis=0)[0]
for ff in [[.4],[.2,.4]]:
 f=np.array(ff)
 t=angles(f,.000005)
 t[-1]=500
 z=np.r_[15.,54.,t]
 def fn(z):return model(z,f)[0][1::2].sum()
 def valid(z):
  w,g,h,lag=model(z,f)
  return np.r_[z[1]-1.2*z[0],5*z[0]-z[1],np.diff(z[2:])-.0001,h-g]
 fit=minimize(fn,z,method='SLSQP',bounds=[(1.e-6,3000)]*len(z),constraints={'type':'ineq','fun':valid},options={'maxiter':1000,'ftol':1e-12})
 w,g,h,lag=model(fit.x,f)
 print(f,fit.fun,fit.success,fit.x,w,g,h,lag[[6,7]])

