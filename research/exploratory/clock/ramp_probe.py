from math import exp,sqrt,pi,fsum
import numpy as np
from scipy.optimize import root
from uptake_five import MAIN, TIMES, FOUR, OUTSIDE, EDGES
from pathlib import Path
import json
def uptake(t):
 if t<.02: return 6*sqrt(t/pi)-3*t
 return 1-6/pi**2*fsum(exp(-pi*pi*t*j*j)/(j*j) for j in range(1,20))

def anti(t):
 if t<.02: return 4*t*sqrt(t/pi)-1.5*t*t
 return t-1/15+6/pi**4*fsum(exp(-pi*pi*t*j*j)/(j**4) for j in range(1,20))

def moving(t,r,w):
 # pair value and derivative
 if t< -1e-12:
  return np.full(2,100.)
 t=max(t,0);l=t*r;u=(t+w)*r
 return np.array([(anti(u)-anti(l))/(w*r),(uptake(u)-uptake(l))/w])

def residual(t,o,g,r,b,h,w,a=.5,A=1.5):
 return sum(wt*moving(t+h,z,w) for z,wt in model)-g*moving(t+b,r,w)-[o,0]
def fit(w,kind,guess,h=.0002):
 def fun(x):
  p,u,v,o,g,r,b=x
  if kind!=5: b=0
  if kind==3: p=0
  ts=[0,p,u,v,1.]
  R=np.stack([residual(t,o,g,r,b,h,w) for t in ts])
  return [R[1,0]+R[2,0], R[1,0]-R[3,0], R[2,0]-R[4,0],
          R[0,0]-R[2,0] if kind==5 else x[-1], R[1,1]*.001 if kind!=3 else p, R[2,1]*.1, R[3,1]*.3]
 sol=root(fun,guess,tol=1e-11)
 p,u,v,o,g,r,b=sol.x
 if kind!=5: b=sol.x[6]=0
 if kind==3: p=sol.x[0]=0
 def f(t):
  return residual(t,o,g,r,b,h,w)
 err=np.max(np.abs(fun(sol.x)))
 return sol.x, f(1)[0]*.5, f(0)[0]-f(1)[0], f(0)[1],err


from channel_order import source
ds,*counts=source(Path('/workspace/scratch/li_source.xlsx'))
models={'pair':[(2,.5),(2/3,.5)]}
for name,k in zip(('A','B'),counts):
 models[name]=[((10/d)**2,c/sum(k)) for d,c in zip(ds,k) if c]

from channel_order import extreme
for idx,case in enumerate(json.loads(Path('/workspace/scratch/clock/ramp.json').read_text())):
 if idx not in (16,18):continue
 name=case['n']; h=case['h'];w=case['w']
 model=models[name]
 p,x,y,o,g,r,b=case['five']
 ts=np.array([0,p,x,y,1])
 def row(t):
  v=t+b
  u,ut=moving(v,r,w)
  ur=((v+w)*uptake((v+w)*r)-v*uptake(v*r)-w*u)/(r*w)
  return [1,u,g*ur,g*ut]
 W=np.stack([row(t) for t in ts])
 a=np.linalg.svd(W.T)[2][-1]
 a=a/sum(a*[1,-1,1,-1,1])
 costs=[sum(z*moving(t+h,(10/d)**2,w)[0] for z,t in zip(a,ts)) for d in ds]
 k=counts[0 if name=='A' else 1]

 J=np.column_stack((W,[1,-1,1,-1,1]))
 U=np.array([[moving(t+h,(10/d)**2,w)[0] for d in ds] for t in ts])
 P=np.linalg.solve(J,U)
 for fixed in [True,False]:
  def sup(costs):
   c=[max(0,v-1) for v in k]
   free=20000-sum(c)
   for i in sorted(range(len(k)),key=costs.__getitem__,reverse=True):
    take=min(free,2 if k[i] else int(not fixed))
    c[i]+=take
    free-=take
   return costs@(np.array(c)/20000-np.array(k)/sum(k))
  print(idx,fixed, np.array([[-sup(-x),sup(x)] for x in P]))
  print('Gains at t0',[sup(U[0]),-sup(-U[0])])

