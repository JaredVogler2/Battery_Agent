import numpy as np
from scipy.optimize import linprog
from rest_design import *
def grid(L=4,T=1,H=2,q=.001,n=600):
 s=np.linspace(0,H,n)[1:]
 k=np.geomspace(.0001,100,2300)
 f=np.exp(-L*k)*(-np.expm1(-T*k))
 g=np.exp(-(L-s)*k[:,None])*(-np.expm1(-k[:,None]*s))
 e=np.ones_like(f)
 # c+ positive, c- negative. assume baseline coeff >0
 A=np.block([[g,-g,-e[:,None]],[-g,g,-e[:,None]]])
 res=linprog(np.r_[s*0+q,s*0,1.],A_ub=A,b_ub=np.r_[f,-f],options={'dual_feasibility_tolerance':1e-9,'primal_feasibility_tolerance':1e-9})
 y=res.x[:n-1]-res.x[n-1:-1]
 dual=res.ineqlin.marginals.reshape(2,-1)
 z=dual[0]-dual[1]
 print(H,res.fun,'#'+str(sum(abs(y)>1e-6)),[tuple(map(float,x)) for x in zip(s[abs(y)>1e-6],y[abs(y)>1e-6])], [tuple(map(float,x)) for x in zip(k[abs(z)>1e-6],z[abs(z)>1e-6])],flush=True)
for H in [.7,1,1.5,2,3,4]:grid(H=H,n=150)
