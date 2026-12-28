from facet_capacity import *
import numpy as np
from scipy.optimize import linprog
from itertools import product
ds,a,b,blocks,_=read(Path('/workspace/scratch/li_source.xlsx'))
rates=np.array([.1,.5,1,3,5,10])
cells=np.array(blocks,dtype=float).transpose(1,0,2)
z=cells[:,:6,:].mean(axis=2)
d=np.array(ds)
edge=np.sqrt(np.r_[d[0]**3/d[1],d[:-1]*d[1:],d[-1]**3/d[-2]])
def envelope(i,p,free=False,rounding=False):
 x=[a,b][i]
 yl,yh=[np.r_[0.,np.cumsum(u)/sum(u)] for u in ([extreme(x,m,False) for m in [False,True]] if rounding else [x,x])]
 starts=np.ravel(rates[:,None]*(edge[:-1] if free else d)**p)
 ends=np.ravel(rates[:,None]*(edge[1:] if free else d)**p)
 return starts,ends,yl,yh

def vertices(I,p,free=False,rounding=False,s=0,ratio=1.):
 Es=[envelope(i,p,free,rounding) for i in I]
 g=[1+s,1-s if ratio==1. else ratio]
 t=np.unique([0]+[v*f for i,(start,end,_,_) in zip(I,Es) for f in [g[i]] for v in np.r_[start,end]])
 def C(t,y,E):
  return y[np.searchsorted(E.reshape(6,-1)[0]/rates[0],t[:,None]/rates,side='right')]
 lo=[];hi=[]
 for i,(start,end,yl,yh) in zip(I,Es):
  lo.append(C(t/g[i]*(1+1e-12),yl,end))
  hi.append(C(t/g[i]*(1+1e-12),yh,start))
 return np.column_stack(lo),np.column_stack(hi)

def optimize(z,lo,hi,cap=280,s=0):
 # dual, direction q, maximize q*z - cap*max q*response
 m,n=lo.shape
 c=np.r_[-z,z,cap]
 ineq=np.vstack([np.c_[hi,-lo,-np.ones(m)],np.r_[np.ones(2*n),0.]])
 sol=linprog(c,ineq,np.r_[np.zeros(m),1],bounds=(0,None))
 if sol.success:return -sol.fun, sol.x[:n]-sol.x[n:2*n]
 raise RuntimeError(sol.message)

import json
def check(p,h,levels,heights,detail=False):
 errs=[];solutions=[]
 for i,W in enumerate([a,b]):
  g=[1,h][i]
  X=[];pos=[];ind=[]
  for j,c in enumerate(W):
   if not c:continue
   cuts=np.r_[edge[j]**p,levels[:,None]/(rates*g),edge[j+1]**p] if False else np.unique(np.r_[edge[j]**p,(levels[:,None]/(rates*g)).ravel(),edge[j+1]**p])
   cuts=cuts[(cuts>=edge[j]**p)&(cuts<=edge[j+1]**p)]
   for u,v in zip(cuts,cuts[1:]):
    if v-u<1e-8*u:continue
    q=(u+v)/2
    X.append(np.sum((rates[:,None]*g*q<levels)*heights,axis=1));pos.append(q);ind.append(j)
  e=np.array(ind)[None,:]==np.flatnonzero(W)[:,None]
  M=np.array(X).T
  ineq=np.r_[np.c_[M,-np.ones(6)],np.c_[-M,-np.ones(6)]]
  sol=linprog(np.r_[np.zeros(len(X)),1.],ineq,np.r_[z[i],-z[i]],np.c_[e,np.zeros(len(e))],np.array(W)[np.flatnonzero(W)]/sum(W))
  if not sol.success: raise RuntimeError(sol.message)
  errs.append(sol.fun)
  solutions.append([(j,pos[j],w) for j,w in enumerate(sol.x[:-1]) if w>1.e-10])
 return max(errs),solutions
for p in (1,2):
 data=json.loads(Path(f'solution{p}.json').read_text())
 record=10
 for j in range(80):
  h=data['shift']
  g=np.repeat([1,h],6)*np.tile(rates,2)
  levels=np.array(data['levels'])
  heights=np.array(data['heights'])
  if j>0:
   ids=np.random.default_rng(j)
   levels=levels*(1+ids.normal(0,.002,len(levels)))
   heights=heights*(1+ids.normal(0,.002,len(heights)))
   heights=heights*min(1,280/sum(heights))
  for iteration in range(18):
   error,q=check(p,h,levels,heights)
   if error<record-1e-10:
    record=error
    print(p,j,iteration,record,len(levels),flush=True)
    Path(f'better{p}.json').write_text(json.dumps(dict(shift=h,levels=levels.tolist(),heights=heights.tolist())))
   if error<1e-8:break
   points=[np.array([d0 for _,d0,v in pts]) for pts in q]
   weights=[np.array([v for _,d0,v in pts]) for pts in q]
   keys=np.unique(np.r_[np.ravel(g[:6,None]*points[0]),np.ravel(g[6:,None]*points[1])])
   keys=keys[np.r_[True,np.diff(keys)/keys[1:]>1e-8]]
   picks=np.r_[(keys[1:]+keys[:-1])/2,2*keys[-1]]
   mat2=np.array([np.cumsum(np.r_[0,weights[i]])[np.searchsorted(points[i],picks/g[6*i+k])] for i in range(2) for k in range(6)])
   sub=linprog(np.r_[np.zeros(len(picks)),1.],np.r_[np.c_[mat2,-np.ones(12)],np.c_[-mat2,-np.ones(12)],[np.r_[np.ones(len(picks)),0]]],np.r_[z.ravel(),-z.ravel(),280])
   if not sub.success or sub.fun>error-1.e-10:break
   if p==1 and j==0 and iteration==7:
    assert sub.fun<1e-8
    plan=[]
    for pts,W in zip(q,[a,b]):
     bins=[[] for _ in W]
     for _,d0,v in pts:
      m=int(np.searchsorted(edge,d0)-1)
      bins[m].append([int(round((d0**2-edge[m]**2)/(edge[m+1]**2-edge[m]**2)*10**10)),int(round(v*sum(W)/W[m]*10**10))])
     plan.append({k:w for k,w in enumerate(bins) if w})
    Path("pattern.json").write_text(json.dumps(plan))
    exit()
   ids=sub.x[:-1]>1.e-8
   levels=picks[ids]
   heights=sub.x[:-1][ids]
  if record<1.e-8:break
