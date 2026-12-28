import numpy as np
from scipy.optimize import linprog
for stages in [[0,1,3,6,12],[1,3,6,12]]:
 x=np.linspace(0,1,2001)
 X=np.column_stack((np.ones(len(stages)),1-x**np.array(stages)[:,None]))
 y=np.array([12,57,88,125,135][-len(stages):]); m,n=X.shape
 r=linprog([0]*n+[1],A_ub=np.c_[np.r_[X,-X],-np.ones(2*m)],b_ub=np.r_[y,-y])
 print(stages,r.fun, X@r.x[:-1],[(i,r.x[i]) for i in np.where(r.x[:-1]>.0001)[0]],r.ineqlin.marginals)
