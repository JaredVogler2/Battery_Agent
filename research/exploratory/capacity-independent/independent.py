"""Standalone A34-A35 reconstruction. Run from the directory containing this file."""
from collections import Counter,defaultdict
from datetime import datetime
from hashlib import sha256
from itertools import groupby
from pathlib import Path
from statistics import mean,median
import csv,re
import numpy as np

RAW=Path('../a123-capacity')
def save(name,records):
 with open(name+'.csv','w') as f:
  w=csv.DictWriter(f,fieldnames=records[0]);w.writeheader();w.writerows(records)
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
save('audit',rows)

seen=set();groups=defaultdict(dict)
for r in rows:
 if r['data'] in seen: continue
 seen.add(r['data'])
 g=groups[r['s'],r['cycle'],r['m']]
 assert r['k'] not in g
 g[r['k']]=r
allpairs=[];allcross=[]
for sid in sorted({r['s']for r in rows}):
 cases=sorted([(g['a'],g['b'])for (s,c,m),g in groups.items() if s==sid and len(g)==2],key=lambda p:p[0]['start'])
 assert all(a['end']<b['start']for a,b in cases) and all(x[1]['end']<y[0]['start']for x,y in zip(cases,cases[1:]))
 print(sid,'missing cycles',sorted(set(range(0,cases[-1][0]['cycle'],300))-{a['cycle']for a,b in cases}))
 for metric in ('','i'):
  q,e='Q'+metric,'E'+metric
  pair=[]
  for j,(a,b) in enumerate(cases):
   Q=(a[q]+b[q])/2;E=(a[e]+b[e])/2;V=E/Q
   if not j:Q0,E0,V0,previous=Q,E,V,V
   profiles=[]
   for (orig,curr) in zip(cases[0],(a,b)):
    x,y=curves[orig['digest']],curves[curr['digest']]
    same=min(x[-1,0],y[-1,0])
    common=np.interp(same,y[:,0],y[:,1])-np.interp(same,x[:,0],x[:,1])
    profiles.append((common,y[-1,1]-x[-1,1]-common))
   common,tail=map(mean,zip(*profiles));hVolt=(V-V0)*(Q+Q0)/2;hQ=(Q-Q0)*(V+V0)/2
   assert abs(hVolt+hQ-E+E0)<1e-11
   r=dict(method=metric or 'c',s=sid,m=a['m'],cycle=a['cycle'],vis=j,E=E,Q=Q,V=V,
          dE=b[e]-a[e],dQ=b[q]-a[q],dV=b[e]/b[q]-a[e]/a[q],dT=b['T0']-a['T0'],
          gap=100*(Q/Q0-E/E0),pctQ=100*Q/Q0,pctE=100*E/E0,err0=Q*V0-E,err1=Q*previous-E,
          dQterm=hQ,dVterm=hVolt,common=common,tail=tail,disagreement=common-hVolt,
          msg=bool(a['messages'] or b['messages']),temp=(a['T0']+b['T0'])/2)
   previous=V;pair.append(r);allpairs.append(r)
  for letter,z in [('A',0),('B',1),('mean',None)]:
   for value in [q,e]:
    vals=[p[z][value]for p in cases] if z is not None else [p[value[0]]for p in pair]
    cc=[p['cycle']for p in pair]
    low=[v<0.8*vals[0] for v in vals]
    candidates=[j for j,b in enumerate(low)if b]
    valid=[j for j in candidates if j+1<len(low) and low[j+1]]
    cross=dict(s=sid,method=metric or 'c',letter=letter,quantity=value[0],initial=vals[0],last=vals[-1],end=cc[-1],
      previous=cc[candidates[0]-1]if candidates else None,first=cc[candidates[0]]if candidates else None,
      confirmed=cc[valid[0]]if valid else None,next=cc[valid[0]+1]if valid else None)
    allcross.append(cross)
save('pairs',allpairs);save('crossings',allcross)
summary=[]
for metric in ['c','i']:
 P=[r for r in allpairs if r['method']==metric]
 for sid in ['all']+sorted({r['s']for r in P}):
  subset=[r for r in P if sid=='all'or r['s']==sid]
  for col in ['dE','dQ','dV','dT','gap','err0','err1','dQterm','dVterm','common','tail','disagreement']:
   U=[x for x in subset if x['vis'] or col in ['dE','dQ','dV','dT']]
   X=np.array([x[col]for x in U]);w=U[abs(X).argmax()]
   summary.append(dict(method=metric,s=sid,quantity=col,n=len(X),positive=(X>0).sum(),negative=(X<0).sum(),
                mean=X.mean(),mae=abs(X).mean(),max=X.max(),min=X.min(),maxabs=abs(X).max(),
                extreme_s=w['s'],extreme_cycle=w['cycle'],over025=(X>.25).sum(),abs004=(abs(X)>.04).sum(),abs2=(abs(X)>2).sum()))
save('summary',summary)


# Cross-check selection and report equal-serial diagnostics separately from visit pooling.
assert len(seen)==235 and len(groups)==120
assert max(abs(r['Q_err']) for r in rows)<.0125 and max(abs(r['E_err']) for r in rows)<.04
assert all(2.4995<=r['cutoff']<=2.5000 and r['counter_reset']==0 for r in rows)
for s in sorted({r['s']for r in rows}):
 x=[r for r in allcross if r['s']==s]
 assert len({(r['first'],r['confirmed'],r['next'])for r in x})==1
 print(s,'previous, first, confirmed on',x[0]['previous'],x[0]['first'],x[0]['next'])
for m in ['c','i']:
 x=[r for r in allpairs if r['method']==m and r['vis']]
 print(m,len(x),'later pairs. Max retention gap in points',max(abs(r['gap'])for r in x))
 for col in ['err0','err1']:
  u=[r for r in summary if r['method']==m and r['s']!='all'and r['quantity']==col]
  print(col,'equal serial MAE, bias',mean(r['mae']for r in u),mean(r['mean']for r in u))
 if m=='i':
  assert max(abs(r['common']+r['tail']-r['dVterm']-r['dQterm'])for r in x)<1e-11
  print('Opposite signs, common-range change vs voltage term',sum(r['common']*r['dVterm']<0 for r in x))
