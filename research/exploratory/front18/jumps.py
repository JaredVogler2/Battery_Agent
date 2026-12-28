from scipy.optimize import brentq
from scipy.special import gammainc
import numpy as np
w=np.array([3470,-2970,2343,-1097,122])/10000
t=np.array([1,2,4,6,12])
g=lambda k:gammainc(4,t*k)@w
p=lambda k:(t**4*np.exp(-t*k))@w
r=[brentq(p,i*.01,(i+1)*.01) for i in range(500) if p(.01*i)*p(.01*i+.01)<0]
print(r,[g(k) for k in r],p(0),w.sum(),-w@np.array([11.4583333,41.6666667,56.25,69.21296296,88.6574074])/sum(abs(w)))
