from data import *
from bisect import bisect_left
import pickle,statistics as st
pairs=pickle.load(open('curves.p','rb'))
e={int(i)-2:{k:float(v) for k,v in r.items()} for i,r in read(20) if int(i)>2}
def raw(idx):
 q,v=pairs[2*idx:2*idx+2]
 j=next(i+1 for i,(a,b) in enumerate(zip(q,q[1:])) if b<a)
 return (list(q[j:]),list(v[j:])),([q[j-1]-x for x in reversed(q[:j])],list(reversed(v[:j])))
prof=[(raw(k-3),raw(k+99)) for k in range(4,101)]
def cross(d,v):
 q,h=d
 hi=next((i for i,s in enumerate(h) if s<=v),None)
 return q[hi] if hi is not None else 1e5
def rev(pair,x):return [c[1][bisect_left(c[0],x)] for c in pair]
def passing(A,B,tol):
 dif=[]
 for i in range(36,21,-1):
  t=i/10
  a,b=[]
def diff(p,tol):
 A,B=p
 out=[]
 for i in range(36,21,-1):
  v=i/10
  a,b=[(cross(d,v+tol),cross(c,v-tol)) for d,c in p]
  if a[1]<A[0][0][-1] and b[1]<B[0][0][-1]:
   out.append((b[0]-a[1],b[1]-a[0],i))
 return (max(out)[0]-min(k[1] for k in out),len(out))
if __name__=='__main__':
 for j in range(2):
  a=[]
  for p in prof:
   d,c=p[j]
   a.append([c[0][-1]-d[0][-1],*(rev(p[j],x)[1]-rev(p[j],x)[0] for x in [0,1,5,10]),d[1][0],c[1][-1]])
  for ar in zip(*a): print(j,min(ar),max(ar),st.median(ar))
  print(a[0],a[-1])
 for j in [0,10,40,82,96]:
  print(j,diff(prof[j],0),diff(prof[j],.005),diff(prof[j],.02))
