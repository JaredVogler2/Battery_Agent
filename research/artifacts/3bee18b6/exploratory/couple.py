from ep import *
from scipy.optimize import least_squares
ks=np.array([.222,.723,3.335])
a=np.array([9.,40.5,50.5])
E=lambda t:gammainc(5,np.outer(t,ks))@a
b0=E([1.])[0]
der=(np.exp(-ks)*ks**5/24)@a
print(b0,der)
rates=np.geomspace(.035,45,1800)
M=(1-np.exp(-np.outer(t-1,rates)))
for k0 in [3.335,5,6,8,10,20,50,100,500,1000,1e6]:
 b=b0+der/k0*(1-np.exp(-(t-1)*k0))
 A=np.vstack([np.column_stack([M,-np.ones(6)]),np.column_stack([-M,-np.ones(6)]),np.r_[np.ones(len(rates)),0]])
 bounds=np.r_[y-b,b-y,100-(b0+der/k0)]
 r=linprog(np.r_[np.zeros(len(rates)),1],A,bounds)
 ids=r.x[:-1]>1e-5
 print(k0,r.fun,rates[ids],r.x[:-1][ids],r.x[:-1].sum()+b0+der/k0)
