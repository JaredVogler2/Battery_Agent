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
def drive(p,h=0.65):
 global record
 g=np.repeat([1,h],6)*np.tile(rates,2)
 occ=np.array([c>0 or e>0 for c,e in zip(a,b)])
 D=np.unique(np.r_[edge[1:][occ],edge[:-1][occ]])
 keys=np.unique(np.ravel(g[:,None]*D**p))
 levels=np.r_[(keys[1:]+keys[:-1])/2,2*keys[-1]]
 L=[];U=[]
 for i in range(12):
  W=np.array([a,b][i//6])
  L.append((g[i]*edge[1:,None]**p<levels).T@(W/sum(W)))
  U.append((g[i]*edge[:-1,None]**p<levels).T@(W/sum(W)))
 l,u=np.array(L),np.array(U)
 m=len(levels)
 mat=np.r_[np.c_[l,np.ones(12)],np.c_[-u,np.ones(12)],np.ones((1,m+1))]
 mat[-1,-1]=0
 best=999
 for j in range(230):
  cost=np.r_[np.zeros(m),-1.] if j==0 else np.r_[np.random.default_rng(j).normal(size=m)*.004,-1.]
  sol=linprog(cost,mat,np.r_[z.ravel(),-z.ravel(),280],bounds=[(0,None)]*m+[(None,None)])
  if sol.x is None or sol.x[-1]<-.24:
   if not j:return
   continue
  ids=sol.x[:-1]>1e-8
  picks=levels.copy()
  if j:
   picks[:-1]=keys[:-1]+(keys[1:]-keys[:-1])*np.random.default_rng(j).random(len(keys)-1)
  e,q=check(p,h,picks[ids],sol.x[:-1][ids])
  for _ in range(8):
   if e<=1e-7:break
   m2=[]
   for ia,pts in enumerate(q):
    m2.extend([np.array([sum(v for _,d0,v in pts if g[6*ia+k]*d0<level) for level in picks[ids]]) for k in range(6)])
   mat2=np.array(m2)
   sub=linprog(np.r_[np.zeros(sum(ids)),1.],np.r_[np.c_[mat2,-np.ones(12)],np.c_[-mat2,-np.ones(12)],[np.r_[np.ones(sum(ids)),0]]],np.r_[z.ravel(),-z.ravel(),280])
   if not sub.success:break
   sol.x[:-1][ids]=sub.x[:-1]
   e2,q=check(p,h,picks[ids],sub.x[:-1])
   if e-e2<1e-6:break
   e=e2
  if e<best:
   best=e
   print(p,h,'margin',round(sol.x[-1],5),'err',e,'count',sum(ids))
  if e<record:
   record=e
   Path('/workspace/scratch/sizing/solution%d.json'%p).write_text(json.dumps(dict(shift=h,levels=picks[ids].tolist(),heights=sol.x[:-1][ids].tolist())))
   if e<1e-7:return True


for p in [1,2]:
 record=900
 for h in ([.685,.69,.672,.68,.7,.674,.679] if p==1 else [.65,.69,.645,.64,.67,.68]):
  if drive(p,h):break

