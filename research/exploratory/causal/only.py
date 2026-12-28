from hunt import *
from scipy.optimize import minimize
def compute(z,e,r=20.):
 x,g,h=z[:3];p,w=z[3:].reshape(-1,2).T
 Z0=(w[:,None]/(p[:,None]+1j*freq)).sum(0)
 d=abs(1+1j*freq*(np.array([x,x*r])[:,None]+Z0))
 dif=A-np.array([g,h])[:,None]/d
 return np.r_[e-dif.flatten(),e+dif.flatten()]
