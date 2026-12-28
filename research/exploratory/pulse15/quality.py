import h5py
from rehm_impedance import *
import sys
from collections import Counter
for model in sys.argv[1:]:
 with h5py.File(FILES[model][0]) as h:
  mc=h['#subsystem#/MCOS'][0]
  sizes=Counter()
  for (c,k,T,s),p,labels in tables(h):
   if k=='GEIS_raw':
    f,x,y=[h[r][0] for r in h[mc[p]][:3,0]]
    idx=np.flatnonzero(~np.isfinite(f+x+y))
    if len(idx):print(model,c,T,s,len(idx),idx[:5],f[idx[:5]])
    if not all(np.diff(f)<0):print(model,c,T,s,"order")
    sizes[tuple(f)]+=1
  print('grids',len(sizes),[(len(f),n) for f,n in list(sizes.items())[:6]])
