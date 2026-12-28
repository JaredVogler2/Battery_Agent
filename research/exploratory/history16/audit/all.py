from cold import *
from statistics import median
import csv
from itertools import groupby
rows=[];excluded=[]
for m,c,s,t,v,i,cq,q,cy,samples in source():
 ix=np.flatnonzero(abs(i)>.05)
 groups=np.split(ix,np.where(np.diff(ix)>1)[0]+1)
 if ('large',100) not in samples:
  details=[]
  for g in groups:
   if t[g[-1]]-t[g[0]]>=180 and np.median(i[g])<-.45:
    a=g[0]; j=g[np.argmin(abs(t[g]-t[a]-100))]
    details.append([round(z,3) for z in [np.median(i[g]), t[g[-1]]-t[a],t[j]-t[a],np.median(i[j-2:j+3])/np.median(i[g]),t[a]-t[a-5], t[a]-t[a-1]] ])
  excluded.append((m,c,s,len(groups),details));continue
 assert len(samples['large',100])==1 and len(samples['small',100])==11
 assert np.all(np.diff(t)>0)
 zmed=np.median([p['z'] for p in samples['small',100]])
 prev=None; counter=0
 block=[]; charges=[]
 for g in groups:
  a,b=g[0],g[-1]
  if 120<t[b]-t[a]<180 and np.median(i[g])>0:charges.append(g)
  if np.median(i[g])<-.06 and prev is not None and t[b]-t[a] <= 12000 and t[b]-t[a]>=120:
   l=t[b]-t[a]>180
   if l and np.median(i[g])!=samples["large",100][0]["amp"]:prev=g; continue
   if l: p=samples['large',100][0]
   else:p=samples['small',100][counter]; counter+=1
   prep=groups[0]
   j=g[np.argmin(abs(t[g]-t[a]-100))]
   v0=median(v[a-5:a]); i0=median(i[a-5:a])
   dip=v0-median(v[j-2:j+3])
   assert abs(dip/p['shape']['norm']-p['z'])<1e-7,(m,c,s,a,b,np.median(i[g]),dip,p['z'],p['shape']['norm'],j,t[j]-t[a])
   largest=lambda arr: float(np.max(abs(arr)))
   def med(delay):
    k=np.argmin(abs(t[:a]-(t[a-1]-delay)))
    return median(v[min(k,a-3)-2:min(k,a-3)+3])
   k=np.searchsorted(t,t[a-1]-1000)
   k4=np.searchsorted(t,t[a-1]-4000)
   sl=slice(a+1,j+3)
   dt=np.diff(t[a:j+3])
   dq=np.diff(q[a:j+3])*3.6e6
   q0=q[a]*3.6e6
   offset=q0/abs(p['amp'])
   after=abs(np.cumsum(dq+dt*i[sl]))
   before=abs(np.cumsum(dq+dt*i[a:j+2]))
   ratio_delta=(q[j]-q[a])*3.6e6/np.sum(-np.diff(t[a:j+1])*i[a+1:j+1])
   firstcharge=charges[0]
   history=t[a]-t[prev[-1]]
   r=dict(model=m,cell=c,soc=s,kind='L' if l else 'S',rep=(0 if l else counter),median=(l or abs(zmed-p['z'])<1e-9),
       z=p['z'],norm=p['shape']['norm'],dip=dip,baseline=v0,i0_ma=i0*1000,pre5_span=t[a-1]-t[a-5],
       pre5_range=np.ptp(v[a-5:a]),pre5_last=v[a-1]-v0,
       pre1s_max_i=largest(i[k:a])*1e3,pre4s_max_i=largest(i[k4:a])*1e3,
       pre1s_range=np.ptp(v[k:a]),pre1s_mad=median(abs(v[k:a]-np.median(v[k:a]))),
       drift1s=med(1000)-v0,drift100=med(100)-v0,drift250=med(250)-v0,drift500=med(500)-v0,
       counterreset=q[a-1]*3.6e6,offset=offset,offset_valid=bool(p['offset'] is not None),right_err=largest(after),left_err=largest(before),
       qratio=ratio_delta,firstq_ratio=q0/abs(i[a]),prev_time=history,prev_current=median(i[prev]),prev_duration=t[prev[-1]]-t[prev[0]],max_gap_pre=max(np.diff(t[prev[-1]:a])),
       prep_duration=t[prep[-1]]-t[prep[0]],prep_end_before=t[firstcharge[0]]-t[prep[-1]],
       first_i=i[a],gap=t[a]-t[a-1],center=t[j]-t[a],window=t[j+2]-t[j-2],window_span=np.ptp(v[j-2:j+3]),first=t[j-2]-t[a],final=t[j+2]-t[a],
       I=p['shape']['hi'],J=p['shape']['lo'].get('suffix',0),latest=p['shape']['latest'],
       nactive=len(g),n1s=a-k,tdiff=max(dt),counterneg=np.any(dq<0),launch_ma=max(abs(i[a-5:a]))*1000,
       maxresidual=largest(i[prev[-1]+1:a])*1e3,cy=cy[a],
       counter_expected=abs(q0+i[a]*.2),pulse_duration=t[b]-t[a],prep_A=median(i[prep]),
       delta_j=i[j]-i[j-1])
   block.append(r)
  prev=g
 print(m,c,s,len(groups),[(round(t[g[0]]/1e3,3),round(np.median(i[g]),4),round((t[g[-1]]-t[g[0]])/1000,4))for g in groups[23:]])
 assert len(block)==12
 L=block[-1]
 for z in block[:-1]:
  z['base_change']=L['baseline']-z['baseline']
  z['zdiff']=z['z']-L['z']
  z['S']=z['dip']*min(1,L['first']/z['latest'])/z['I']
  z['H']=L['dip']/L['J']
  z['E']=(z['S']-z['H'])/(min(1,L['first']/z['latest'])/z['I']+1/L['J'])
  for k in ('pre5_range','pre5_last','drift1s','drift100','drift250','drift500','pre1s_range'):
   f=min(1,L['first']/z['latest'])/z['I']
   z['alt_'+k]=((z['dip']-abs(z[k]))*f-(L['dip']+abs(L[k]))/L['J'])/(f+1/L['J'])
 rows.extend(block)
print('excluded',*excluded,sep='\n')
with open('summary.csv','w') as h:
 w=csv.DictWriter(h,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
