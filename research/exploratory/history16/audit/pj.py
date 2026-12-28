from cold import *
from statistics import median
from pulse_kinetics import bounds
import pandas as pd
rows=[]
for m,c,s,t,v,i,cq,q,cy,samples in source():
 if c!="PJ005":continue
 ix=np.flatnonzero(abs(i)>.05)
 groups=np.split(ix,np.where(np.diff(ix)>1)[0]+1)
 S=[];L=[];prep=[]
 for g in groups:
  a,b=g[0],g[-1];amp=-np.median(i[g])
  good=120<t[b]-t[a]<180
  if good and amp<0:
   prep.append(g)
  if amp<.06 or t[b]-t[a]>12000 or (not good and not .45<amp<1.28):continue
  j=g[np.argmin(abs(t[g]-t[a]-100))]
  v0=median(v[a-5:a]); i0=median(i[a-5:a]); norm=i0-median(i[j-2:j+3]); dip=v0-median(v[j-2:j+3]); z=dip/norm
  info=dict(v0=v0,i0=i0,norm=norm,dip=dip,z=z,amp=amp,a=a,j=j,b=b)
  print(c,s,amp,good,len(g),round(t[a]-t[a-1],3));assert max(abs(i[a-5:a]))<.03 and t[a]-t[a-5]<275 and 0.97<=norm/amp<=1.03
  if good:S.append(info)
  else:L.append(info)
 target=max(L,key=lambda r:r['amp'])
 r=target
 a=r['a']; j=r['j']; loc=t[a:j+3]-t[a]; mag=r['i0']-i[a:j+3]
 assert min(mag)>0
 tau=t[j]-t[a]
 J=min(ip.suffix_floor(loc,mag,k-a,tau) for k in range(j,j+3))
 assert r['amp']/median(z['amp'] for z in S)>8.5 or c=='PJ005'
 if ('large',100) in samples:assert abs(samples['large',100][0]['z']-r['z'])<1e-6
 med=median(z['z'] for z in S)
 for cnt,z in enumerate(S):
  a=z['a']; j=z['j']; I=z['i0']-min(i[a:j+1]); lag=t[j]-t[a-1]; f=min(1,tau/lag)/I
  E=(f*z['dip']-r['dip']/J)/(f+1/J)
  S1=f*(z['dip']-5*z['norm']);H1=(r['dip']+5*r['norm'])/J
  b=bounds(S1,H1,I,J,10) if S1>H1 else ('compatible',(0,0,0))
  assert b[0]=='compatible'
  prepulse=prep[0] if len(prep) else g
  start=prepulse[0]
  arr=v[start-5:start]
  rows.append(dict(model=m,cell=c,soc=s,rep=cnt+1,med=abs(z['z']-med)<1e-8,eligible=('large',100) in samples,
    tau=tau,I=I,J=J,base_diff=r['v0']-z['v0'],mid=r['z'],small=z['z'],delta=z['z']-r['z'],E=E,share=b[1][1],
    before_ms=t[start]-t[0],prev5_slope=(v[a-1]-v[a-5]),before_1s=median(v[a-25:a-20])-z['v0'],pre4s=median(v[a-81:a-76])-z['v0'],
    before_charge=median(arr)-z['v0'],charge_amp=median(i[prepulse]),prep2large_ms=t[r['a']]-t[S[10]['b']],
    slope_5=(np.median(v[a-5:a])-np.median(v[a-10:a-5]))))
A=pd.DataFrame(rows)
A.to_csv('pj.csv',index=False)
for g in [A]:
 print(g.cell.unique())
 for G in [g[g.med],g]:
  print(G[['tau','E','delta','share','pre4s','before_1s','slope_5','before_charge','prep2large_ms']].describe().round(6).T.to_string())
  print(G.groupby('cell').agg({'E':['min','median','max'],'share':['min','median','max'],'delta':['min','median','max']}))
  print([(e,(G.E>e).sum(),(G.groupby(['cell','soc']).E.min()>e).sum())for e in (0,.5,1,2,3,5)])
 print(g[g.med][['cell','soc','tau','E','delta','share']].round(5).to_string(index=False))
