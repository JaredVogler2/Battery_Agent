import xlrd, numpy as np
from scipy.optimize import linprog
b=xlrd.open_workbook('/workspace/scratch/kinetic-audit/niu.xls')
def get(i):
 s=b.sheet_by_name('Figure'+i)
 return np.array([s.col_values(k,1) for k in (1,2)])
def fit(f,a,n=1000,pr=False):
 x=f**2;y=a**2
 b=x*y
 q=[]
 for i in range(len(x)):
  for j in range(i):
   if b[j]!=b[i]:
    t=(y[i]-y[j])/(b[j]-b[i])
    if t>0:q.append(t)
 T=np.r_[0,q,1e30]
 vals=y[:,None]+b[:,None]*T
 v=vals.max(0)/vals.min(0); j=np.argmin(v)
 pair=np.sqrt(max(max(np.maximum.accumulate(a)/a),max(np.maximum.accumulate(f*a)/(f*a))))
 pair=np.sqrt(max(max(a/np.minimum.accumulate(a)),max(np.maximum.accumulate(f*a)/(f*a))))
 t=10**np.linspace(-12,12,n+1)
 m=1/(y[:,None]+b[:,None]*t); m/=m.max(0)
 r=linprog(np.r_[np.zeros(len(t)),1],np.r_[np.c_[m,-np.ones(len(f))],np.c_[-m,np.zeros(len(f))]],np.r_[np.zeros(len(f)),-np.ones(len(f))])
 if pr:
  print('times',np.sqrt(t[r.x[:-1]>0])/(2*np.pi),'single',np.sqrt(T[j])/(2*np.pi),'dual',[(round(f[i%len(f)],2),i<len(f),round(w,5)) for i,w in enumerate(-r.ineqlin.marginals) if w>0])
 return np.flatnonzero(-r.ineqlin.marginals>1e-9),np.sqrt(t[r.x[:-1]>0])
from collections import Counter
for id in ['2a','3a','3b','3c','3d','3e','3f']:
 f,a=get(id)
 counts=Counter()
 for ix in [np.arange(len(f)),np.flatnonzero(f<=10.001),np.flatnonzero(f<=2.5),np.flatnonzero(f>=.04),np.arange(1,len(f)-1)]+[np.delete(np.arange(len(f)),j) for j in range(len(f))]:
  os,t=fit(f[ix],a[ix],2000)
  m=len(ix)
  alt=sorted((i%m,'-' if i>=m else '+') for i in os)
  counts[''.join(v for i,v in alt)]+=1
 print(id,counts)
