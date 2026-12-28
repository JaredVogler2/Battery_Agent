from inspect2 import *
a,b=estimates()
for n,off in [(4,0),(4,100)]:
 s=sl=sr=common=0
 for i in range(n,101):
  idx=(i-1 if off else i-3)+off
  c,v=q[2*idx:2*idx+2]
  j=next(i+1 for i,(x,y) in enumerate(zip(c,c[1:])) if y<x)
  sl+=sum((y-x)*a for x,y,a in zip(c[j:],c[j+1:],v[j:]))
  sr+=sum((y-x)*b for x,y,b in zip(c[j:],c[j+1:],v[j+1:]))
  lim=a[i][0]
  common+=sum((y-x)*(l+r)/2 for x,y,l,r in zip(c[j:],c[j+1:],v[j:],v[j+1:]) if y<=lim)
  s+=(a if off==0 else b)[i][1]
 print('sums',s,sl,sr,common)
