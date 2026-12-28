"""Read raw Arbin-derived MAT uniformly with no project imports. Extracted arrays are private scratch."""
from pathlib import Path
from scipy.io import loadmat
import numpy as np,re,csv,json
from datetime import datetime
from hashlib import sha256
from collections import Counter,defaultdict
from concurrent.futures import ProcessPoolExecutor
def stamp(x):
 x=x.strip()
 if x.endswith('M'):return datetime.strptime(x,('%Y-%m-%d'if '-'in x else '%m/%d/%Y')+' %I:%M:%S %p')
 return datetime.strptime(x,'%m/%d/%Y %H:%M:%S.%f')
def one(r):
 file=Path('..')/str(r['i'])/r['name'];x=loadmat(file,simplify_cells=True)['meas']
 t,i,v,T,q,w,ts=[x[k]for k in ('Time','Current','Voltage','Battery_temp_DegC','Ah','Wh','TimeStamp')]
 start,end=stamp(ts[0]),stamp(ts[-1])
 case=file.name.split('_')[2];cycle=int(file.stem.split('#')[-1]);folder=int(file.parent.name.split()[-1])
 arm=file.stem.split('_dchg_')[1].split('_')[0].strip('()')if '0.5C' in file.name else file.stem.split('_dchg_')[0].split('_')[-1]
 key=case+'_'+str(folder)+'_'+arm
 nominal={'1C':3,'2C':6}.get(arm,1.5)
 dt=np.diff(t);I=-i[1:];V=v[1:];h=dt/3600
 dQ=I*h;dW=dQ*V;tol=.024*dt/3600
 Q,W=dQ.sum(),dW.sum();Qct,Wct=q[0]-q[-1],w[0]-w[-1]
 mins,maxs=max(abs(i+nominal)),max(abs(dt))
 sdict=dict(step=dt.min()<=0,wall=abs((end-start).total_seconds()-t[-1]+t[0])>60,gap=dt.max()>2,current=mins>.024,cutoff=abs(v[-1]-2.5)>.002,nonfinite=not np.all(np.isfinite(i+v+t)))
 warning='+'.join(k for k,x in sdict.items()if x)
 dig=sha256(np.asarray([t,i,v],'<f8').tobytes()).hexdigest()
 np.save('cache/'+key,np.array([h,I,V]))
 tempbad=np.count_nonzero(~((T>=5)&(T<=50)))
 return dict(key=key,case=case,folder=folder,cycle=cycle,arm=arm,record=file.name,start=start.isoformat(),end=end.isoformat(),T0=T[0],badT=tempbad,reason=warning,first=v[0],last=v[-1],devI=mins,mindt=dt.min(),maxdt=dt.max(),drift=(end-start).total_seconds()-t[-1]+t[0],Q=Q,W=W,Qct=Qct,Wct=Wct,flag=bool(abs(Q-Qct)>.015 or abs(W-Wct)>.054),resets=bool((np.diff(q)>0).any()or(np.diff(w)>0).any()),Qlo=(dQ-tol).sum(),Qhi=(dQ+tol).sum(),Wlo=(dQ-tol)@(V-.002),Whi=(dQ+tol)@(V+.002),Qtrap=-(i[1:]+i[:-1])@h/2,Wtrap=-(i[1:]*v[1:]+i[:-1]*v[:-1])@h/2,digest=dig)
if __name__=='__main__':
 Path('cache').mkdir(exist_ok=True)
 L=json.load(open('../all_rates.json'))+json.load(open('../oneC.json'))
 with ProcessPoolExecutor(3)as pool, open('all.csv','w')as dest:
  for j,r in enumerate(pool.map(one,L,chunksize=15)):
   if not j:w=csv.DictWriter(dest,fieldnames=list(r));w.writeheader()
   w.writerow(r)
   if j%200==0:print('processed',j,flush=True);dest.flush()
