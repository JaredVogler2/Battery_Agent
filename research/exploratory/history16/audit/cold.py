from pathlib import Path
import numpy as np, h5py, rehm_impedance as z, impedance_pulses as ip
def source():
 for m in ('HAKADI','CY'):
  with h5py.File('/workspace/scratch/pulse15/'+z.FILES[m][0]) as h:
   mc=h['#subsystem#/MCOS'][0]
   for (c,k,T,s),p,labels in z.tables(h):
    if T!=10 or k!='timeseries_raw':continue
    t,v,i,cq,q,w,hq,cycle=[h[r][0] for r in h[mc[p]][:,0]]
    samples=ip.pulses(t,v,i,q)
    t=(t-t[0])*3600000
    yield m,c,s,t,v*1e3,i,cq,q,cycle,samples
if __name__=='__main__':
 seen=set()
 for m,c,s,t,v,i,cq,q,cycle,samples in source():
  if c in seen or ('large',100) not in samples:continue
  seen.add(c)
  print(m,c,s,len(i),'tdiff',np.min(np.diff(t)),np.max(np.diff(t)))
  ix=np.flatnonzero(abs(i)>.05)
  groups=np.split(ix,np.where(np.diff(ix)>1)[0]+1)
  print('n',len(groups))
  prev=None
  for g in groups:
   a,b=g[0],g[-1]
   if t[b]-t[a]<20:continue
   print(a,b,'tS',round(t[a]/1e3,3),'dMS',round(t[b]-t[a],4),'i',round(np.median(i[g]),4),'v0',round(v[a-1],3),'gap',round(t[a]-t[a-1],5),'before',round((t[a]-t[prev])/1e3,5) if prev else None,'qM',round(q[a]*3.6e6,6),round(q[b]*3.6e6,3),'cycle',cycle[a])
   prev=b
