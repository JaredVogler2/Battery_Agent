from probe import *
from scipy.optimize import minimize
def model(z,fre):
 X,Y=z[:2];t=z[2:]
 d=X-(Y-X)/19
 w=weight(fre,t)*d
 Z=1+1j*freq*(np.array([X,Y])[:,None]-np.sum(w[::2,None]/(t[::2,None]+1j*freq),axis=0))
 Z2=1+1j*freq*(np.array([X-d,Y-d])[:,None]+np.sum(w[1::2,None]/(t[1::2,None]+1j*freq),axis=0))
 a,b=abs(Z),abs(Z2);g=np.amax((A-.0495)*np.maximum(a,b),axis=1);h=np.amin((A+.0495)*np.minimum(a,b),axis=1)
 return w,g,h,np.diff(np.angle(Z,deg=True),axis=0)[0]
for ff in [[.4],[.2,.4]]:
 f=np.array(ff)
 t=angles(f,.000005)
 t[-1]=20 if len(ff)==1 else 60
 z=np.r_[15.,54.,t]
 def fn(z):return model(z,f)[0][1::2].sum()
 def valid(z):
  w,g,h,lag=model(z,f)
  return np.r_[z[1]-1.2*z[0],5*z[0]-z[1],np.diff(z[2:])-.0001,h-g]
 fit=minimize(fn,z,method='SLSQP',bounds=[(1.e-6,1000)]*2+[(1e-6,.40),(.41,3000)] if len(ff)==1 else [(1e-6,1000)]*2+[(1e-6,.076),(.077,.4),(.41,3),(3.1,3000)],constraints={'type':'ineq','fun':valid},options={'maxiter':1000,'ftol':1e-12})
 w,g,h,lag=model(fit.x,f)
 print(f,fit.fun,fit.success,fit.x,w,g,h,lag[[6,7]])

