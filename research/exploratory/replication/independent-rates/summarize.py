from main import *
P=pd.read_csv('prefix.csv')
for cap,z in P.groupby('cap'):
 states=[];Z=z.copy()
 Z['excluded']=(Z.err_min>0)|(Z.err_max<0)
 print(cap,'n',len(Z),'nans',Z.error.isna().sum(),'error range mV',1000*Z.error.min(),1000*Z.error.max(),'mean',1000*Z.error.mean(),'mae',1000*Z.error.abs().mean(),'excl',sum(Z.excluded),'positive',sum(Z.err_min>0))
 for c,g in Z.groupby('case'):
  t=g.iloc[-1];a=g.iloc[0]
  states.append(dict(c=c,n=len(g),gain=1000*(t.span-a.span),lo=1000*(t.lo-a.hi),hi=1000*(t.hi-a.lo),zeroexcluded=sum(g.excluded),positive=(g.err_min>0).sum(),initial=1000*a.error,initial_r=a.excluded,last=1000*t.error,last_r=t.excluded,mae=1000*g.error.abs().mean()))
 print(pd.DataFrame(states).round(5).to_string(index=False))
 print('closest',Z.assign(distance=np.minimum(abs(Z.err_min),abs(Z.err_max))).nsmallest(2,'distance')[['case','cycle','err_min','err_max']].to_string(index=False))
