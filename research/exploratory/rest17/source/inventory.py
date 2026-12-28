from borealis import MANIFEST,path_for
from a123_extract import seconds
from pathlib import Path
from hashlib import sha256
from itertools import groupby
from multiprocessing import Pool
from statistics import median
import csv
def one(entry):
 path=path_for(Path('../../a123'),entry)
 data=path.read_bytes()
 assert sha256(data).hexdigest()==entry['sha256']
 rowiter=csv.reader(data[data.index(b'Time Stamp,'):].decode('latin1').splitlines())
 next(rowiter); next(rowiter)
 prev=None
 out=[]
 for (proc,step),rows in groupby((r for r in rowiter if r[2]!='MSG'),lambda r:(r[7],int(r[1]))):
  r=list(rows)
  if proc=='HPPC_4pulse_Return' and step in (3,13,23,33,5,15,25,35,7,17,27,37):
   t=[seconds(a[4]) for a in r]
   dt=[round(y-x,4) for x,y in zip(t,t[1:]) if x<5.5]
   if not dt or not prev:continue
   near=lambda z:min(t,key=lambda x:abs(x-z))
   out.append(dict(archive=entry['archive'],file=path.name,step=step,cycle=path.parent.name,
    preceding_step=prev[0][1],preceding_status=prev[-1][2],n=len(r),start=t[0],stop=t[-1],
    zero=int(all(float(a[9])==0 for a in r)),pause=int(all(a[2].startswith('PAU') for a in r)),
    active_s=seconds(prev[-1][4]),a=median(float(a[9]) for a in prev),start_prog=round(seconds(r[0][3])-seconds(prev[-1][3]),5),
    min_dt=min(dt),median_dt=median(dt),max_dt=max(dt),near4=near(4),near41=near(4.1),near5=near(5),endflag=int('*' in r[-1][2]),
    nactive=len(prev),start_at0=int(float(prev[-1][9])<0),t40=t[39] if len(t)>49 else -1,t41=t[40] if len(t)>49 else -1,t50=t[49] if len(t)>49 else -1,lead41=round(t[40]-t[39],4) if len(t)>49 else -1,lead50=round(t[49]-t[39],4) if len(t)>49 else -1,minGap=min([y-x for x,y in zip(t[:-2],t[1:-1])],default=-1),finalTie=int(t[-1]==t[-2]),strict=int(all(seconds(b[4])>seconds(a[4]) for a,b in zip(r,r[1:])))))
  prev=r
 return out
if __name__=='__main__':
 info=list(csv.DictReader(MANIFEST.open(),delimiter='\t'))
 with Pool(4) as pool:
  out=[entry for file in pool.map(one,info) for entry in file]
 with open('timing.csv','w') as f:
  w=csv.DictWriter(f,out[0].keys());w.writeheader();w.writerows(out)
 print(len(info),len(out))
