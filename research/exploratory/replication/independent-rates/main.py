from types import SimpleNamespace
import pandas as pd,numpy as np
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
D=pd.read_csv('all.csv').sort_values(['case','start','arm']).drop_duplicates('digest')
def visits(first=False,temp=False):
 cases=defaultdict(list)
 for (c,k),block in D.groupby(['case','folder']):
  b={x.arm:SimpleNamespace(**x._asdict()) for x in block.itertuples()}
  r=[b.get('a1'if first else 'a2',b.get('a')),b.get('1C'),b.get('2C')]
  if any(x is None or pd.notna(x.reason) or (temp and x.badT) for x in r):continue
  assert r[0].end<r[1].start and r[1].end<r[2].start
  cases[c].append(r)
 return cases

def crossing(y):
 a=y<.8*y[0]
 candidates=np.where(a)[0];confirmed=np.where(a[1:] & a[:-1])[0]
 return (int(candidates[0]) if len(candidates) else -1,int(confirmed[0]) if len(confirmed) else -1)
def analyze(cases,method=''):
 xing=[];entries=[]
 for c,L in cases.items():
  cycles=[r[1].cycle for r in L]
  for arm,items in zip(['0.5','1','2'],zip(*L)):
   for name in ('W','Q'):
    y=np.array([getattr(r,name+method) for r in items]);f,g=crossing(y)
    xing.append(dict(case=c,n=len(L),final=cycles[-1],arm=arm,term=name,first=cycles[f]if f>=0 else None,prior=cycles[g-1]if g>=0 else None,confirmed=cycles[g]if g>=0 else None,confirm_next=cycles[g+1]if g>=0 else None))
  for j,(a,r,b)in enumerate(L):
   row=dict(case=c,folder=r.folder,cycle=r.cycle,half_cycle=a.cycle,two_cycle=b.cycle,start_temp_span=max(x.T0 for x in L[j])-min(x.T0 for x in L[j]))
   for name in ['W','Q']:
    value=lambda x:getattr(x,name+method)
    lo=lambda x:getattr(x,name+'lo')
    hi=lambda x:getattr(x,name+'hi')
    a0,r0,b0=L[0]
    row[name]=100*(value(a)/value(a0)-value(b)/value(b0))
    row[name+'lo']=100*(lo(a)/hi(a0)-hi(b)/lo(b0))
    row[name+'hi']=100*(hi(a)/lo(a0)-lo(b)/hi(b0))
   def full(item):
    h,i,v=np.load('cache/'+item.key+'.npy')
    return np.r_[0,np.cumsum(h*i)],np.r_[0,np.cumsum(h*i*v)]
   qa,wa=full(a);qb,wb=full(b);q=min(qa[-1],qb[-1])
   row['common']=np.interp(q,qa,wa)-np.interp(q,qb,wb)
   row['tail']=wa[-1]-wb[-1]-row['common']
   entries.append(row)
 return pd.DataFrame(xing),pd.DataFrame(entries)
def prefix(x,cap):
 # LP exact extrema for each possible last included interval. Current errors
 # enter as box-constrained capacities. The last interval may be fractional.
 h,i,v=np.load('cache/'+x.key+'.npy')
 l=h*(i-.024);u=h*(i+.024)
 ql=np.r_[0,np.cumsum(l)];qu=np.r_[0,np.cumsum(u)];el=np.r_[0,np.cumsum(l*v)]
 q0=np.r_[0,np.cumsum(h*i)];e0=np.r_[0,np.cumsum(h*i*v)]
 if ql[-1]<cap:return [np.nan]*3
 y=np.interp(cap,q0,e0)/cap
 left=qu.searchsorted(cap)-1;right=ql.searchsorted(cap)-1
 a,b=np.inf,-np.inf
 d=u-l;order=np.argsort(v[:right]);tol=1e-10
 for j in range(left,right+1):
  # Assign as much extra charge as optimal to high- or low-voltage samples
  # before endpoint j, subject to remaining charge in [0,u_j].
  req=cap-ql[j];lower=max(0.,req-u[j]);upper=min(qu[j]-ql[j],req)
  assert lower<=upper+tol
  ix=order[order<j]
  coeff=v[ix]-v[j];sizes=d[ix];tot=sizes.sum();base=el[j]+req*v[j]
  if len(ix):
   xs=np.cumsum(sizes)
   nsmall=np.searchsorted(coeff,0)
   minvol=xs[nsmall-1]if nsmall else 0.
   qmin=min(upper,max(lower,minvol))
   qmax=min(upper,max(lower,tot-minvol))
   a=min(a,base+np.minimum(sizes,np.maximum(0.,qmin-(xs-sizes)))@coeff)
   b=max(b,base+np.minimum(sizes,np.maximum(0.,xs-(tot-qmax)))@coeff)
  else:a=min(a,base);b=max(b,base)
 assert a/cap-tol<=y<=b/cap+tol
 return [y,a/cap-.002,b/cap+.002]
def score(p):
 c,sources,cap=p
 vals=np.array([prefix(x,cap)for x in sources]);middle,upper,lower=vals.T
 z=np.dot([2/3,-1,1/3],middle)
 return dict(case=c,cycle=sources[1].cycle,cap=cap,span=middle[0]-middle[2],lo=upper[0]-lower[2],hi=lower[0]-upper[2],error=z,
   err_min=(2*upper[0]+upper[2])/3-lower[1],err_max=(2*lower[0]+lower[2])/3-upper[1])
if __name__=='__main__':
 S=visits()
 X,G=analyze(S)
 X.to_csv('cross.csv',index=False);G.to_csv('gaps.csv',index=False)
 print(X.to_string(index=False));print(G.groupby('case').tail(1).to_string(index=False))
 with ProcessPoolExecutor(3)as pool:
  out=[]
  for cap in [1.5,.75,1.]:
   items=[(c,s,cap)for c,h in S.items()for s in h]
   for j,a in enumerate(pool.map(score,items,chunksize=8)):
    out.append(a)
   pd.DataFrame(out).to_csv('prefix.csv',index=False);print('done',cap,flush=True)

