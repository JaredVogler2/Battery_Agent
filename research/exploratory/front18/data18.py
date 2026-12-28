from im18 import dark
import numpy as np
from scipy.optimize import linprog
ys = np.nonzero(dark[50:580,156:180].sum(1)>8)[0]+50
xs = np.nonzero(dark[525:551,150:750].sum(0)>8)[0]+150
print(xs,ys)
xs=np.array([223.5,243,282.5,321.5,439.5,675.5])
ys=np.array([502,371.5,308.5,252.5,168.5,130.5])
times = np.array([1,2,4,6,12,24])
vals=(551.5-ys)*100/432
print(vals)
for j in [0,1,2,[1,3,4,5]]:
 ix=slice(j,None) if isinstance(j,int) else j
 x=np.linspace(.0001,.99999,12000)
 X=np.column_stack((np.ones(len(times[ix])),1-x**times[ix,None])); y=vals[ix];m,n=X.shape
 for allow in [False,True]:
  r=linprog([0]*n+[1],A_ub=np.c_[np.r_[X,-X],-np.ones(2*m)],b_ub=np.r_[y,-y],bounds=[(None,None) if allow else (0,None)]+[(0,None)]*n)
  print(j,allow,round(r.fun,5),X@r.x[:-1],[(float(x[i-1]) if i else 0,round(float(r.x[i]),4)) for i in np.where(r.x[:-1]>.0001)[0]],(r.ineqlin.marginals[:m]-r.ineqlin.marginals[m:]).round(5))
