import csv,re
from scipy.io import loadmat
from pathlib import Path
import numpy as np,pandas as pd
L=list(csv.DictReader(open('/workspace/Battery_Agent/projects/ageing/duque.tsv'),delimiter='\t'))
def samples():
 for x in L:
  f=Path(x['archive'],x['name']); m=loadmat(f,simplify_cells=True)['meas']
  yield f,m
if __name__=='__main__':
 data=[]
 for f,m in samples():
  c=re.search(r'_(.*?)_protocol_',f.name.split('_',1)[1])[1]
  t,v,i,q,w,T=[np.asarray(m[k])for k in ('Time','Voltage','Current','Ah','Wh','Battery_temp_DegC')]
  ts=m['TimeStamp']
  data.append(dict(f=f.stem,c=c,cy=int(f.stem.split('#')[-1]),k=int(f.parent.name.split()[-1]),n=len(t),t0=t[0],t1=t[-1],lo=np.min(np.diff(t)),hi=np.max(np.diff(t)),Tlo=min(T),Thi=max(T),Tbad=np.sum(~np.isfinite(T)),V0=v[0],V1=v[-1],Vlo=min(v),Vhi=max(v),Ilo=min(i),Ihi=max(i),nond=sum(abs(i+3)>.1),bad=np.sum(~np.isfinite(t+v+i+q+w)),q0=q[0],q1=q[-1],w0=w[0],w1=w[-1],qrev=sum(np.diff(q)>0),wrev=sum(np.diff(w)>0),pw=np.max(abs(v*i-m['Power'])),ts0=str(ts[0])[:70],ts1=str(ts[-1])[:70],tsdtype=ts.dtype,lb=str(m.get('label',''))[:75],description=m['description'][:60]))
 D=pd.DataFrame(data);D.to_csv("rawcheck.csv",index=False)
 print(D.groupby('c').first().T.to_string()[:3900]); print(D.select_dtypes('number').agg(['min','max']).T)
