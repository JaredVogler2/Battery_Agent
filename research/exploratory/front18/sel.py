import numpy as np
from scipy.optimize import linprog
times=np.array([1,2,4,6,12,24])
y=(551.5-np.array([502,371.5,308.5,252.5,168.5,130.5]))*100/432
def delay(d,n=2000):
 x=np.linspace(0,1,n+1)
 M=1-x[None,:]**(times[:,None]-d)
 m=len(x)
 v=linprog([0]*m+[1],A_ub=np.r_[np.c_[np.r_[M,-M],-np.ones(12)],np.array([[1]*m+[0]])],b_ub=np.r_[y,-y,100],options=dict(primal_feasibility_tolerance=1e-9,dual_feasibility_tolerance=1e-9))
 if not v.success:return v.message
 return (v.fun,[(float(x[k]),round(float(a),5))for k,a in enumerate(v.x[:-1]) if a>1e-6],(M@v.x[:-1]-y).round(6),v.ineqlin.marginals.round(5))
for minutes in [49,50,50.5,51,51.5,52]:print(minutes,delay(minutes/60))
