from ep import *
def lp(j=10,d=60):
 r=np.geomspace(.02,20,3000);s=1 if j==1 else -1
 bases=lambda ts:np.column_stack([gammainc(j,np.outer(np.maximum(np.array(ts)-d/60*(j==1),0),r)),np.ones(len(ts))])
 a=bases(t);x=bases([1.35])[0]
 A=np.vstack([a,-a,np.ones(len(x))]);b=np.r_[y+1,1-y,100]
 sol=linprog(s*x,A,b,options={'dual_feasibility_tolerance':1e-9})
 u=sol.x;ix=u[:-1]>1e-6
 print(j,d,sol.fun*s,'BASE',u[-1],'mass',sum(u),'\n',r[ix],u[:-1][ix],a@u-y,'\n',sol.ineqlin.marginals)
for j in [10,11]:
 lp(j)
for d in [69,70]:
 lp(1,d)
