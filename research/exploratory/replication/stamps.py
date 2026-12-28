from inspectduque import *
from datetime import datetime
from collections import Counter
def stamp(x):
 x=x.strip()
 if '-' in x:return datetime.strptime(x,'%Y-%m-%d %I:%M:%S %p')
 if x.endswith('M'):return datetime.strptime(x,'%m/%d/%Y %I:%M:%S %p')
 return datetime.strptime(x,'%m/%d/%Y %H:%M:%S.%f')
c=Counter()
for f,m in samples():
 try:
  z=[stamp(x)for x in m['TimeStamp']];r=np.array([(x-z[0]).total_seconds()for x in z])
  offset=(z[0]-datetime.strptime(f.name[:14],'%m-%d-%y_%H.%M')).total_seconds()
  diff=max(abs(r-m['Time']))
  if not 0<=offset<60 or diff>1.01 or min(np.diff(r))<0 or str(m['description'].split()[-1])!=f.stem.split('#')[-1]:print(f.name,offset,diff)
  c[('diff',round(diff,1))]+=1
  c[('zeros',sum(np.diff(r)==0))]+=1
 except Exception as exc: print(f.name,str(exc))
print(c)
