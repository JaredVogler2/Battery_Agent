from main import visits
from scipy.io import loadmat
import numpy as np,json,pandas as pd
from datetime import datetime
from pathlib import Path
from functools import lru_cache
from itertools import product
from math import inf
from scipy.optimize import linprog
import time
R=Path('..')
files={Path(r['name']).name:R/str(r['i'])/r['name']for k in ['all_rates','oneC']for r in json.load(open(R/(k+'.json')))}
grid=np.arange(1,31)/20
pad=1e-7
tags=np.array(['lo1','1hi','lohi','above','below'])
@lru_cache(None)
def raw(base,j):
 d=loadmat(files[base], simplify_cells=True)['meas']
 t,i,v,T=[d[k] for k in ('Time','Current','Voltage','Battery_temp_DegC')]
 tau=np.diff(t)
 assert np.min(tau)>0 and np.max(tau)<=2 and -i.min()<=j+.024 and -i.max()>=j-.024
 assert ((T>=5)&(T<=50)).all()
 err=np.abs(i+j).max()+.024+pad
 # Direct test each interval for possible containment.
 q=np.cumsum(-tau*i[1:]);dx=.024*(t[1:]-t[0])
 l=np.r_[0.,(q-dx)[:-1]]/3600-1e-10
 h=(q+dx)/3600+1e-10
 boxes=[]
 for x in grid:
  k=np.flatnonzero((l<=x)&(x<=h))+1
  assert len(k) and k[-1]-k[0]==len(k)-1
  V=temp=None
  V=v[k];temp=T[k]
  boxes.append([V.min()-.002-pad,V.max()+.002+pad,temp.min()-pad,temp.max()+pad,k[0],k[-1]])
 return np.array(boxes),[j-err,j+err]
def analyze(r):
 dd,rr=zip(*(raw(a.record,j)for a,j in zip(r,[1.5,3.,6.])))
 theta=[(B-A)/(C-A)for A,B,C in product(*rr)]
 a,b=min(theta),max(theta)
 W=np.array([[1,-1,0],[0,1,-1],[1,0,-1],[1-a,-1,a],[b-1,1,-b]])
 z=np.stack(dd)
 U,V,G,H=z[:,:,0],z[:,:,1],z[:,:,2],z[:,:,3]
 c=(W@(U+V)/2+abs(W)@(V-U)/2)
 m=np.stack([-s*W@(G+H)/2+abs(W)@(H-G)/2 for s in [1,-1]])
 return np.stack([np.stack([c,m[k]])for k in range(2)]),z,(a,b)
def label(i,cycles):
 vi,rem=divmod(i,150); wi,xi=divmod(rem,30)
 return str(cycles[vi])+'/'+str(grid[xi])+'/'+tags[wi]
def intervals(C,M):
 # scalar voltage inequality: C*y + M >= -1, y=1/abs(gamma)
 vv=np.full(C.shape,np.nan)
 np.divide(-(M+1),C,where=C!=0,out=vv)
 lower=np.where(C>0,vv,-np.inf)
 upper=np.where(C<0,vv,np.inf)
 L=lower.argmax(1);R=upper.argmin(1)
 l=np.maximum(0,lower.max(1));u=upper.min(1)
 assert not ((C==0)&(M<-1)).any()
 return l,u,L,R
def common(cycles,l,u):
 # evaluate all closeable right ends and beyond all lower endpoints.
 candidates=np.unique(np.r_[u[(u>0)&np.isfinite(u)],l.max()+1])
 out=((candidates[:,None]>=l)&(candidates[:,None]<=u)).sum(1)
 best=out.argmax(); y=candidates[best]
 bad=cycles[(l>y)|(u<y)]
 return len(cycles)-out[best],','.join(map(str,bad)),y
def solve(data,cohort,cell,s,cycles):
 n=len(cycles); C,M=(a.reshape(n,-1)for a in data)
 c=C.ravel();m=M.ravel()
 sol=linprog([0,1],A_ub=np.c_[-c,-2*np.ones(len(c))],b_ub=m,bounds=(0,None),method='highs')
 assert sol.success
 y,t=sol.x
 marks=np.flatnonzero(abs(c*y+m+2*t)<1e-8)
 # verify active lower bounds with direct two-line intersection.
 if y>1e-9:
  i,j=marks[c[marks].argmin()],marks[c[marks].argmax()]
  assert c[i]<0<c[j]
  yy=(m[j]-m[i])/(c[i]-c[j]); assert abs(y-yy)<1e-5
 else: assert max(c[marks])<0
 l,u,L,R=intervals(C,M)
 info=dict(visit=cycles,cohort=cohort,cell=cell,sign=s,low=l,high=u,wL=[label(150*k+i,cycles)for k,i in enumerate(L)],wR=[label(150*k+i,cycles)for k,i in enumerate(R)])
 skip=dict(BOOST=1085,CC=1123).get(cell,-1);keep=cycles!=skip
 drop,bad,besty=common(cycles,l,u)
 return dict(cohort=cohort,cell=cell,sign=s,n=n,t=t,y=y,active='|'.join(label(i,cycles)for i in marks),
   single=','.join(map(str,cycles[(l>u)|(u<=0)])),failed=drop,omit=bad,besty=besty,without=common(cycles[keep],l[keep],u[keep])[0],
   lower=max(l),upper=min(u),maxlo=label(150*l.argmax()+L[l.argmax()],cycles),minhi=label(150*u.argmin()+R[u.argmin()],cycles)),pd.DataFrame(info)
def run():
 result=[];inter=[];details=[]
 for typ in ['primary','first','compact']:
  for key,vec in visits(first=typ=='first',temp=True).items():
   if typ=='compact':vec=[v for v in vec if all((datetime.fromisoformat(b.start)-datetime.fromisoformat(a.end)).total_seconds()<=14400 for a,b in zip(v,v[1:]))]
   cyc=np.array([v[1].cycle for v in vec]);array=[]
   for v in vec:
    vals,box,(alpha,beta)=analyze(v)
    array.append(vals)
    for j,p in enumerate(v):
     for k,x in enumerate(grid):
      w=box[j,k]
      details.append(dict(cohort=typ,case=key,cycle=v[1].cycle,q=x,arm=p.arm,lowV=w[0],highV=w[1],lowT=w[2],highT=w[3],row1=int(w[4]),row2=int(w[5]),alpha=alpha,beta=beta))
   for k,sign in enumerate(['positive','negative']):
    s,w=solve(np.array(array)[:,k].transpose(1,0,2,3),typ,key,sign,cyc)
    result.append(s);inter.append(w)
 res=pd.DataFrame(result);res.to_csv('local-result.csv',index=False); pd.concat(inter).to_csv('local-intervals.csv',index=False)
 pd.DataFrame(details).to_csv('local-boxes.csv',index=False)
 print(res.query('cohort=="primary"').round(7).to_string(index=False),flush=True)
if __name__=='__main__':run()
