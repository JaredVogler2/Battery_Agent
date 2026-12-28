from probe import *
def finite():
 t=angles(freq,.001)
 nodes=np.array([float(format(v,'.4g')) for v in t])
 print(nodes.tolist())
 for L in (5e4,1e5,2e5,1e6):
  nodes[-1]=L
  w=weight(freq,nodes)*dd
  F=1+1j*freq*(R[:,None]-np.sum(w[::2,None]/(nodes[::2,None]+1j*freq),axis=0))
  d=abs(F)
  gains=np.amax((A-.05)*d,axis=1);maxg=np.amin((A+.05)*d,axis=1)
  gs=(gains+maxg)*.5
  print(L, max(abs(gs[:,None]/d-A).flatten()),gs,w[1::2].sum(),-w[::2].sum(),np.diff(np.angle(F,deg=True)[:,[6,7]],axis=0).flatten())
if __name__=='__main__':finite()
