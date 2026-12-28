from inspect16 import *
from collections import Counter
import pickle
def runs(t,I):
 x=np.flatnonzero(I<-.3)
 return [g for g in np.split(x,np.where(np.diff(x)>1)[0]+1) if len(g)>3 and .15<t[g[-1]]-t[g[0]]<12]
seen=Counter()
obs=[]
for m,c,T,s,t,u,i,d in subset(temps=[10,20,25,30,35,45],socs=[15,30,45,60,75]):
 t=(t-t[0])*3600
 gs=runs(t,i)
 p=[]
 for g in gs:
  a,b=g[0],g[-1]
  before=np.where(abs(i[:a])>.03)[0]
  j=before[-1]+1 if len(before) else 0
  pre=t[a-1]-t[j]
  p.append([round(x,5) for x in [pre,t[b]-t[a],t[a]-t[a-1],-np.median(i[g]),max(abs(i[j:a]),default=1.)]])
 seen[(m,len(gs),sum(q[0]>=3000 for q in p))]+=1
 obs.append((m,c,T,s,p))
print(seen)
for m in FILES:
 z=[r for r in obs if r[0]==m]
 print(m,len(z))
 print(*z[:2],sep='\n')
 print('anomalous',*[r for r in z if len(r[-1])!=3 or min(x[0] for x in r[-1])<3000][:3],sep='\n')
 for key in range(5):
  v=[x[key] for r in z for x in r[-1]]
  print(np.percentile(v,[0,5,50,95,100]))
with open('runs16.pkl','wb') as f:pickle.dump(obs,f)
