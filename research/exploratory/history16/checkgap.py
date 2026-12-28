from inspect16 import subset
from pulse_history import *
for m,c,T,s,t,u,i,d in subset(['CY'],[10],[60]):
 t=(t-t[0])*3600
 a,b=long_runs(t,-i)[-1]
 print(m,c,T,s,t[a],t[b],t[a-1]-t[a-2])
 for j in np.where(np.diff(t)>200)[0]:
  print('gap',j,t[j],t[j+1],u[j],u[j+1],i[j],i[j+1])
 print('max',sorted(np.diff(t[:a]))[-8:])
