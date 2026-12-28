"""Independent integer-channel reconstruction of A34, A35 and A38. Args: raw_folder repository."""
import sys
from collections import defaultdict
from datetime import datetime
from hashlib import sha256
from itertools import groupby
from pathlib import Path
from statistics import mean
import csv,re
import numpy as np

RAW=Path(sys.argv[1])
def clock(x):
 h,m,s=x.split(':');return (3600*int(h)+60*int(m))*1000+int(s.replace('.',''))
def wall(r):return datetime.strptime(r[0],'%m/%d/%Y %I:%M:%S %p' if ' ' in r[0] else '%m/%d/%Y')
def digest(x):return sha256(x).hexdigest()
def parse(f):
 raw=f.read_bytes();rows=list(csv.reader(raw.decode('latin1').splitlines()))
 k=next(i for i,r in enumerate(rows)if r[:1]==['Time Stamp'])
 meta=dict((r[0],r[1])for r in rows[:k] if len(r)>1)
 s=re.search(r'SN\d+',meta['Battery Name'])[0]
 m=int(meta['Measurement ID']);visit=int(f.parent.name.split()[1]);which=f.stem[-1]
 assert f.stem.startswith(str(m)+'_') and meta['Test section'].endswith('Cap_1C'+which)
 R=rows[k+2:]; messages='|'.join(r[8] for r in R if r[2]in ['ERR','MSG'])
 R=[r for r in R if r[2] not in ['ERR','MSG']]
 status=[(st,list(it))for st,it in groupby(R,key=lambda x:x[2])]
 assert [p for p,_ in status]==['PAU','DCH','PAU']
 pre,D,post=[it for _,it in status];start=pre[-1]
 steps=np.array([clock(r[4])for r in D],dtype='int64')
 dt=np.diff(np.r_[0,steps]);pg=np.array([clock(r[3])for r in D])
 real=np.array([(wall(r)-wall(D[0])).total_seconds() for r in D])
 assert np.all(dt>=0)
 def col(i):return np.array([int(r[i].replace('.','')) for r in D],dtype='int64')
 V,I,T,C,W=map(col,range(8,13))
 Q=(round(float(start[11])*1e4)-C[-1])/1e4
 E=(round(float(start[12])*1e4)-W[-1])/1e4
 dq=-I*dt/36e9;de=-V*I*dt/36e13
 allcounts={float(r[13]) for r in R}
 a=dict(path=str(f),source=f.parts[2],digest=digest(raw),data=digest(str(R).encode()),s=s,m=m,cycle=visit,k=which,
       start=wall(R[0]),end=wall(R[-1]),charge_end=wall(start),dch_last=wall(D[-1]),
       Q=Q,E=E,Qi=dq.sum(),Ei=de.sum(),Q_err=Q-dq.sum(),E_err=E-de.sum(),V=E/Q,Vi=de.sum()/dq.sum(),
       cutoff=V[-1]/1e4,minV=V.min()/1e4,loI=I.min()/1e4,hiI=I.max()/1e4,
       T0=float(start[10]),T1=T[0]/1e4,T2=T[-1]/1e4,Tmax=T.max()/1e4,Tmin=T.min()/1e4,
       t=steps[-1]/1e3,pre=clock(start[4])/1e3,post=clock(post[-1][4])/1e3,
       program_drift=np.ptp(pg-steps)/1e3,wall_drift=np.ptp(real-steps/1e3),max_gap=dt.max()/1e3,
       duplicate=int((dt==0).sum()),counter_reset=int((np.diff(C)>0).sum()+(np.diff(W)>0).sum()),
       startW=float(start[12]),endEjump=float(post[0][12])-W[-1]/1e4,
       count_field=sorted(allcounts),messages=messages)
 return a,np.c_[np.cumsum(np.r_[0,dq]),np.cumsum(np.r_[0,de])]

rows=[];curves={}
for file in sorted(RAW.glob('*/*/Cycle */*.csv')):
 r,c=parse(file);rows.append(r);curves[r['digest']]=c
assert len(rows)==241


seen=set();groups=defaultdict(dict)
for r in rows:
 if r['data'] in seen: continue
 seen.add(r['data'])
 g=groups[r['s'],r['cycle'],r['m']]
 assert r['k'] not in g
 g[r['k']]=r

def released(suffix):
    with (Path(sys.argv[2])/'projects/ageing/results'/f'a123_capacity_{suffix}.csv').open() as f:
        return list(csv.DictReader(f))


def close(x,y):
    if abs(float(x)-float(y))>5e-6:
        raise AssertionError((x,y))


assert len(seen)==235 and len(groups)==120
pairs = {(r['record'],r['meter']):r for r in released('pairs')}
windows = {(r['record'],r['arm']):r for r in released('window_cases')}
robust = [r for r in released('window_robustness') if r['cell']=='all']
margins = defaultdict(dict)
checked = 0
for (s,c,m),g in groups.items():
    if len(g)!=2:
        continue
    a,b = g['a'],g['b']
    key = s+'_'+str(m)
    assert a['end']<b['start']
    for metric,suffix in (('counter',''),('integral','i')):
        for unit,column in [('Wh','E'),('Ah','Q')]:
            avg = mean(r[column+suffix] for r in (a,b))
            if abs(avg-float(pairs[key,metric][unit]))>1.1e-9:
                raise AssertionError(key)
    checked += 1
    if c==0 or a['messages'] or b['messages']:
        continue
    initial, = [v for (ss,cc,_),v in groups.items() if ss==s and cc==0 and len(v)==2]
    for arm in ('a','b'):
        x,y = curves[initial[arm]['digest']].T
        q,w = curves[g[arm]['digest']][-1]
        assert q<x[-1]
        full = (w/q-y[-1]/x[-1])*1000
        point = windows[key,arm]
        close(full,point['full_mV'])
        close((w-np.interp(q,x,y))/q*1000,point['common_mV'])
        for pct in (0,.1,.5,1,2):
            p = pct/100
            lo,hi = q*(1-p)/(1+p),q*(1+p)/(1-p)
            nodes = np.unique(np.clip(x,lo,min(x[-1],hi)))
            if hi>=x[-1]:
                margin = 0.
            else:
                v = np.min(np.interp(nodes,x,y)/nodes)
                margin = min(full,1000*(v-w/q))/2
            margins[pct][key,arm] = margin
print('Verified all Wh and Ah means in',checked,'pairs and both voltage changes in',len(windows),'traces.')
assert checked==115 and len(windows)==220
for r in robust:
    z = margins[float(r['gain_pct'])]
    cutoff = float(r['mV'])
    assert sum(m>cutoff for m in z.values())==int(r['reversal'])
    events = [sum(z[k,arm]>cutoff for arm in ('a','b')) for k in {k for k,a in z}]
    assert events.count(2)==int(r['both']) and sum(n>0 for n in events)==int(r['either'])
print('Confirmed all',len(robust),'gain/voltage scenarios including both repeats.')
