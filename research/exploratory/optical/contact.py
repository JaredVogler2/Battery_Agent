from optical_relaxation import *
from optical_controls import read_pairs
from math import sqrt
def limits(a,e):
 p=max(v for f,v in a)
 L=[(f*f,max(0,v/p-e)**2) for f,v in a]
 U=[(f*f,(v/p+e)**2) for f,v in a]
 s,t=0,float('inf')
 for x,l in L:
  for y,h in U:
   slope=x*l-y*h
   if slope>0:t=min(t,(h-l)/slope)
   if slope<0:s=max(s,(h-l)/slope)
   if slope==0 and h<l: return None
 return (s,t) if s<=t else None
for tag,rows,g in read_pairs(Path('../kinetic-audit/niu.xls')):
 X,Y=[[(v[0],v[i]) for v in rows] for i in (1,2)]
 for e in [.027,.03,.05,.075,.1,.15]:
  a,b=limits(X,e),limits(Y,e)
  print(tag,e, [sqrt(b[0]/a[1]),sqrt(b[1]/a[0]) if a[0] else 'inf'] if a and b else None)
 for r in [1,g]:
  l,t=0,.5
  for k in range(60):
   e=(l+t)/2
   a,b=limits(X,e),limits(Y,e)
   if a and b and max(a[0]*r**2,b[0])<=min(a[1]*r**2,b[1]):t=e
   else:l=e
  print(tag,r,t)

