from main import *
from scipy.optimize import linprog
from scipy.sparse import csr_matrix
def exact_lp(x,cap):
 h,i,v=np.load('cache/'+x.key+'.npy')
 lo,hi=h*(i-.024),h*(i+.024)
 feasible=range(np.cumsum(hi).searchsorted(cap),np.cumsum(lo).searchsorted(cap)+1)
 floors=[]
 for j in feasible:
  bounds=np.stack((lo[:j+1],hi[:j+1]),axis=1);bounds[-1,0]=0
  A=csr_matrix(np.ones((1,j+1)))
  extreme=[]
  for sign in (1,-1):
   sol=linprog(sign*v[:j+1],A_eq=A,b_eq=[cap],bounds=bounds,method='highs',options={'primal_feasibility_tolerance':1e-9,'dual_feasibility_tolerance':1e-9})
   assert sol.success,sol.message
   extreme.append(sol.fun/cap-.002)
  floors.append(extreme)
 got=np.min(floors,axis=0)*[1,-1]
 return got,len(feasible)
cases=visits()
for name,cy in [('CC2',1879),('NEGPulse',1395)]:
 xv=next(z for z in cases[name] if z[1].cycle==cy)
 M=[]
 for x in xv:
  got,n=exact_lp(x,1.5);approx=prefix(x,1.5)[1:]
  err=max(abs(got-approx));print(name,cy,x.key,n,got,err,flush=True);assert err<1e-8
  M.append(got)
 print('LP interpolation exclusion bounds mV',name,cy,(2*M[0]/3+M[2]/3-M[1][::-1])*1000,flush=True)
