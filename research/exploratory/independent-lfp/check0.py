from pathlib import Path
from itertools import groupby,combinations
import csv,math,statistics as st,collections as cc

def ms(x):
 h,m,s=x.split(':')
 return ((int(h)*60+int(m))*60+int(s[:2]))*1000+int(s[3:])
def integer(x):return int(x.replace('.',''))
def inspect(f):
 allrows=list(csv.reader(f.open()))
 rows=allrows[17:]
 serial=allrows[3][1].split()[2]
 print(f.name,serial,len(rows))
 assert all(len(r)==15 for r in rows)
 # All instrument channels in 1/10000 units. Aggregate watt-hours at step level.
 step=[];v0=w0=q0=0
 idups=cc.Counter()
 mismatch=[];mtrans=[];phaseQ=[];phaseW=[];zeros=[];Iwarn=[];times=[];stepTimes=[]
 lastprog=None
 for (pr,s,d),rr in groupby(rows,key=lambda z:(z[7],int(z[1]),z[2])):
  z=list(rr); w=q=t=0
  for i,r in enumerate(z):
   dt=ms(r[4])-t
   assert dt>=0
   if dt==0:idups[d]+=1
   t+=dt
   if lastprog is not None:
    err=ms(r[3])-lastprog-dt
    if i:mismatch.append(err)
    else:mtrans.append(err)
   lastprog=ms(r[3])
   v,I=map(integer,r[8:10])
   if (d=='DCH' and I>=0) or (d=='CHA' and I<=0) or (d=='PAU' and I!=0):Iwarn.append((pr,s,d,I))
   q-=I*dt; w-=I*v*dt
  qw=integer(z[-1][11]);ww=integer(z[-1][12])
  tokens=(pr,s,d,t,len(z))
  Q=q/36e9;W=w/36e13
  phaseQ.append(((q0-qw)/1e4-Q,tokens))
  phaseW.append(((w0-ww)/1e4-W,tokens))
  step.append((pr,s,d,t/1e3,(q0-qw)/1e4,(w0-ww)/1e4,Q,W,z))
  q0=qw;w0=ww
 print('clocks intra',min(mismatch),max(mismatch),'inter',min(mtrans),max(mtrans),sum(mtrans),'zero Δt rows',idups,'I issues',len(Iwarn),Iwarn[:2])
 print('largest step Q,W mismatch',max(phaseQ,key=lambda x:abs(x[0])),max(phaseW,key=lambda x:abs(x[0])))
 rests=[];jd=[];chkw=[];chkq=[];chkmain=[];check1=[];T=[]
 for j,(pr,s,d,t,A,W,Q,Y,z) in enumerate(step):
  if pr!='HPPC_Multi_Pulse_A12' or d!='PAU' or t<1700:continue
  assert step[j-1][2]=='DCH'
  assert 9990<=ms(z[0][4])<=10020 and 1800000<=ms(z[-1][4])<=1800050
  assert W==0 and A==0 and Q==0 and Y==0
  jd.append(j)
  Qs=(integer(z[-1][11])-q0)/1e4
  Ws=(integer(z[-1][12])-w0)/1e4
  tail=step[j+1:]
  Qint=math.fsum(x[6] for x in tail);Wint=math.fsum(x[7] for x in tail)
  assert abs(Ws-math.fsum(x[5] for x in tail))<1e-10
  assert abs(Qs-math.fsum(x[4] for x in tail))<1e-10
  chkw.append((Ws-Wint,len(jd)));chkq.append((Qs-Qint,len(jd)))
  mains=[x for x in tail if x[0]==pr and x[2]=='DCH']
  Wmain=math.fsum(x[5]for x in mains);Wmainint=math.fsum(x[7] for x in mains)
  chkmain.append(Wmain-Wmainint)
  check1.append((len(jd),integer(z[0][8]),integer(z[-1][8]),Ws,round(Wint,6),round(Wmain,5),Qs))
  T.extend([float(z[0][10]),float(z[-1][10])])
  rests.append((integer(z[0][8]),integer(z[-1][8]),Ws,Wint,Wmain,Wmainint,Qs,Qint))
 print('max |meter-integration| W,Q,mainW',max(chkw,key=lambda x:abs(x[0])),max(chkq,key=lambda x:abs(x[0])),max(map(abs,chkmain)))
 print('T rest range',min(T),max(T),'step counts',len(step),'full W/Q',-w0/1e4,-q0/1e4)
 print('tail W,Q',check1)
 print('disch main steps',[(s,round(t,2),len(z),z[-1][8])for p,s,d,t,a,w,q,y,z in step if p=='HPPC_Multi_Pulse_A12' and d=='DCH'])
 print('return seq lengths',[(len([x for x in step[j+1:k] if x[0]=='HPPC_4pulse_Return']),sum(x[2]=='CHA' for x in step[j+1:k])) for j,k in zip(jd,jd[1:]+[len(step)])])
 assert len(rests)==12
 return serial,rests
base=dict(inspect(f)for f in sorted(Path('.').glob('*HPPC.csv')))
def distance(a,b,m):
 return (abs(a[0]-b[0]),abs(a[1]-b[1]),max(abs(a[0]-b[0]),abs(a[1]-b[1])))[m]
def estimate(j,target,donor,m,h):
 if m==3:return st.mean(r[h] for r in donor),0
 if m==4:return donor[j][h],0
 d=[distance(target,b,m) for b in donor]
 low=min(d)
 return st.mean(b[h] for b,x in zip(donor,d) if x==low),int(d.count(low)>1)
for h,label in enumerate(('meter','integral','main','main_int'),2):
 print('MODEL',label)
 for m,mname in enumerate(('10s','last','pair','mean','position')):
  se=[];row=[];ties=0;cases=[]
  for sid,data in base.items():
   e=[]
   for j,r in enumerate(data):
    pairs=[estimate(j,r,D,m,h)for did,D in base.items() if did!=sid]
    y=st.mean(x[0]for x in pairs)
    ties+=sum(x[1]for x in pairs)
    e.append(y-r[h]);cases.append((y-r[h],sid,j+1,y,r[h]))
   row.append((round(st.mean(map(abs,e)),8),round(max(e),8),sum(v>.25 for v in e)))
   se+=e
  print(mname,round(st.mean(map(abs,se)),9),'bias',round(st.mean(se),8),'peak',max(cases),'min',round(min(se),8),'over',sum(v>.25 for v in se),'ties',ties,'cells',row)
for m in range(3):
 print('amb',m)
 allp=[(s,j,r) for s,d in base.items() for j,r in enumerate(d,1)]
 print('pooled exact',[(s,j,t,k,a[2],b[2])for(s,j,a),(t,k,b) in combinations(allp,2) if distance(a,b,m)==0])
 for sid,D in base.items():
  for eps in [0,10,50]:
   pairs=[(abs(a[2]-b[2])/2,j+1,k+1) for (j,a),(k,b) in combinations(enumerate(D),2) if distance(a,b,m)<=eps*2]
   print(sid,eps,len(pairs),max(pairs,default=0))
