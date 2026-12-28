import numpy as np
from rehm_impedance import *
from pulse_history import long_runs
import sys
sys.path.append('../history16')
from inspect16 import subset
for m,c,T,s,t,v,i,q in subset(temps=(10,),socs=(45,)):
 t=(t-t[0])*3600
 for a,b in long_runs(t,-i):
  start = np.flatnonzero(abs(i[b+1:])<.03)[0]+b+1
  st=t[start]
  z=np.searchsorted(t,st+14.)
  print(m,c,round(-i[a+20],3),round(t[b]-t[a],3),round(t[start]-t[b],3),z-start, np.round([np.min(np.diff(t[start:z])),np.max(np.diff(t[start:z])),max(abs(i[start:z]))],6))
