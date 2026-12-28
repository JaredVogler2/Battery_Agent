from acquire_rates import *
import csv
from scipy.io import loadmat
import numpy as np
from datetime import datetime
import time
def stamp(z):
 z=z.strip()
 fmt='%Y-%m-%d %I:%M:%S %p' if '-'in z else ('%m/%d/%Y %I:%M:%S %p'if z.endswith('M')else '%m/%d/%Y %H:%M:%S.%f')
 return datetime.strptime(z,fmt)
def audit(r):
 p=target(r)
 for j in range(200):
  if p.is_file():break
  time.sleep(1)
 m=loadmat(p,simplify_cells=True)['meas'];t=m['Time'];times=m['TimeStamp']
 c=p.name.split('_')[2];cy=int(p.stem.split('#')[-1]);k=int(p.parent.name.split()[-1]);a=p.name.split('_dchg_')[1].split('_')[0].strip('()')if '0.5C'in p.name else '2C'
 fname=datetime.strptime(p.name[:14],'%m-%d-%y_%H.%M')
 name=m['description']
 dr=re.search(r'(\d+)\s*$',name)
 start=stamp(times[0]);end=stamp(times[-1])
 dig=hashlib.sha256(np.ascontiguousarray([t,m['Current'],m['Voltage']],dtype='<f8').tobytes()).hexdigest()
 return dict(name=p.name,fields='|'.join(sorted(m)),group=c,folder=k,case=a,cycle=cy,stamp=start.isoformat(),end=end.isoformat(),start_delta=(start-fname).total_seconds(),duration_delta=(end-start).total_seconds()-(t[-1]-t[0]),mint=np.min(np.diff(t)),maxt=np.max(np.diff(t)),first=t[0],description=name,dmatch=bool(dr and int(dr[1])==cy),data=dig,raw=hashlib.sha256(p.read_bytes()).hexdigest())
with open('rates_meta.csv','w')as out:
 for j,r in enumerate(L):
  try:one=audit(r)
  except Exception as ex:print('ERR',target(r),str(ex),flush=True);continue
  if j==0:w=csv.DictWriter(out,fieldnames=list(one));w.writeheader()
  w.writerow(one)
  if j%100==0:print(j,flush=True);out.flush()
