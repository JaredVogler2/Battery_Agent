from rehm_impedance import *
import h5py
root=Path('/workspace/scratch/pulse15')
def subset(models=tuple(FILES),temps=(10,),socs=None):
 for model in models:
  with h5py.File(root/FILES[model][0],'r') as h:
   mc=h['#subsystem#/MCOS'][0]
   for (cell,kind,T,s),p,cols in tables(h):
    if kind=='timeseries_raw' and (temps is None or T in temps) and (socs is None or s in socs):
     refs=h[mc[p]][:,0]
     yield model,cell,T,s,*[h[r][0] for r in refs[:3]],h[refs[cols.index('Ah_step_discharge_Ah')]][0]
if __name__=='__main__':
 done=set()
 for model,cell,T,s,t,u,i,d in subset(socs=[45]):
  if model in done:continue
  done.add(model)
  print(model,cell,T,s,t.shape,t[0],t[-1])
  t=(t-t[0])*3600
  for g in np.split(np.arange(len(t)),np.flatnonzero(np.diff(np.sign(i)*(abs(i)>.05)))+1)[:60]:
   a,b=g[0],g[-1]
   print('%6d %6d %10.4f %10.4f %9.5f %9.5f %9.5f %9.5f'%(a,b,t[a],t[b],i[a],np.median(i[g]),u[a],u[b]))
