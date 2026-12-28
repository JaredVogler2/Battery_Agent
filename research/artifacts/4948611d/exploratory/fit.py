import numpy as np,sys
sys.path.append('source/projects/frontiers/adaptive')
from recovery import observations
from scipy.special import gammainc
from scipy.optimize import linprog
t=np.array(list(observations()))
y=np.array(list(map(float,observations().values())))
k=np.geomspace(.0001,1e4,600)
def go(j,r,err=1,dyn=True):
 K=k if j==5 else np.tile(k,2)
 D=0*K if j==5 else np.repeat([0.,1.],len(k))
 def mat(z):
  z=np.atleast_1d(z)
  return np.c_[np.ones(len(z)),gammainc(j,(z[:,None]-D).clip(0)*K)]
 L,H=y-err,y+err
 A=np.r_[mat(t+H/r*dyn),-mat(t+L/r),np.ones((1,len(K)+1))]
 b=np.r_[H,-L,100.]
 res=linprog(np.r_[np.zeros(len(K)+1),1.],np.c_[A,np.r_[-np.ones(12),0]],b)
 u=res.x[:-1];m=np.nonzero(u[1:]>1e-7)[0]
 print(j,r,round(res.fun,5), np.round(-res.ineqlin.marginals,4) if res.fun>1e-6 else '',u[0].round(4),list(zip(K[m].round(5),D[m],u[m+1].round(4))))
 return mat,A,b
for r,e,j in [(50,0.5,5),(60,0.5,5),(100,.99,1),(50,1.3,1),(50,1,1),(60,1,1),(75,1,1),(85,1,1),(90,1,1)]:
 mat,A,b=go(j,r,e)
 res=linprog(np.r_[np.zeros(A.shape[1]),1.],np.c_[A,np.r_[-np.ones(12),0]],b,bounds=[(.00001,None)]+[(0,None)]*(A.shape[1]-1)+[(None,None)])
 print('precise',r,e,j,res.fun,'mult',(-res.ineqlin.marginals).round(8).tolist())
 print('witness',res.x[0],[(round(float(k[(i-1)%len(k)]),9),int(i>len(k)),round(float(res.x[i]),8)) for i in range(1,len(res.x)-1) if res.x[i]>1e-6])
