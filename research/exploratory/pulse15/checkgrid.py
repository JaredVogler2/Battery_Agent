from rehm_impedance import *
from collections import Counter
import sys
grid={}
for m,c,T,s,f,x,y in spectra('.',sys.argv[1:]):
 g=grid.setdefault(tuple(f),[]);g.append((m,c,T,s))
print(len(grid))
for f,g in list(grid.items())[:5]:print(len(g),g[0],np.round(f[::5],5))
for i,u in enumerate(grid):np.savetxt(f"g{i}.txt",u)
