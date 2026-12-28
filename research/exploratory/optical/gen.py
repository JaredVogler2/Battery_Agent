import numpy as np, json
from scipy.optimize import linprog
from optical_relaxation import load,Path
data=load(Path('../kinetic-audit/niu.xls'))
f,y=np.array(data['2b'],float).T
y=-np.deg2rad(y)
x=np.log(np.array(data['2a'],float)[:,1])
x=x-x[0]
t=np.r_[0.,np.geomspace(.0001,.01,200),np.geomspace(.010001,.99999,6400),np.geomspace(1.,1e5,1400),np.inf]
C=np.diff(np.arctan(t[None,:]/f[:,None]),axis=1)
u=t[None,:-1]**2
G=np.diff(np.c_[.5*np.log((u+f[:,None]**2)/(u+f[0]**2)),np.zeros(len(f))],axis=1)
def run(free,K):
 n=C.shape[1]; b=np.ones(len(f))
 B=np.column_stack((b,f))[:,:2*free]
 m=np.c_[C,B,0*b];g=np.c_[G,np.zeros_like(B),b]
 q=np.log(K)-1.5e-7
 r=linprog(np.r_[np.zeros(n+2*free+1),1],np.r_[np.c_[m,-b],np.c_[-m,-b],np.c_[g,0*b],np.c_[-g,0*b]],np.r_[y,-y,x+q,-x+q],bounds=[(0,1)]*n+[(None,None)]*(2*free+1)+[(0,None)],options=dict(dual_feasibility_tolerance=1e-10,primal_feasibility_tolerance=1e-10))
 if not r.success:raise ValueError(r.message)
 w,z,l,r2=np.split(r.ineqlin.marginals,4)
 ph,amp=w-z,l-r2
 seg=[]
 for j,c in enumerate(r.x[:n]):
  if c<=1.e-9:continue
  start,end=t[j],t[j+1]
  if c<.999999999:
   assert np.isfinite(end)
   start,end=(start+end)/2-c*(end-start)/2,(start+end)/2+c*(end-start)/2
  if seg and seg[-1][1]==start:seg[-1][1]=end
  else:seg.append([start,end])
 print(free,K,r.fun*180/np.pi,len(seg),flush=True)
 def sparse(w):return {str(i):float(x) for i,x in enumerate(w) if abs(x)>1e-9}
 return dict(free=free,K=K,p=sparse(ph),q=sparse(amp),phase=list(map(float,r.x[n:-2])) if free else [0.,0.],bands=[[float(l),float(u) if np.isfinite(u) else None] for l,u in seg])
results=[run(free,k) for free in [False,True] for k in [1.1175,1.12,1.13,1.15]]
Path('witness.json').write_text(json.dumps(results,indent=1))
