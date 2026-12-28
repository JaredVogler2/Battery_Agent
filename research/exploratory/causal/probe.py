import numpy as np
from scipy.optimize import brentq
from contact_phase import contact,Path
file=Path('/workspace/scratch/kinetic-audit/niu.xls')
data=contact(file)
freq,x,y=np.array(data,dtype=float).T
A=np.stack([x/x.max(),y/y.max()])
R=np.array([15.,54.]);dd=R[0]-(R[1]-R[0])/19
def angles(f,base=0):
 b=np.sqrt(f*f+base**2)
 c=np.sqrt(2*(b+base))
 def phi(t):return np.arctan2(np.sqrt(t)*c,t-b).sum()*2/np.pi
 return base+np.r_[0.,[brentq(lambda t:phi(t)-i,0,1.e7,xtol=1.e-18) for i in range(len(f)*2-1,0,-1)]]
def weight(f,t):
 return -np.array([np.prod(u*u+f*f)/np.prod(np.delete(t,i)-u) for i,u in enumerate(t)])
def calc(f,t):
 w=weight(f,t)*dd
 Z=(w[::2,None]/(t[::2,None]+1j*freq[None,:])).sum(0)*-1
 H=1/(1+1j*freq[None,:]*(R[:,None]+Z))
 gain0=np.max((A-.05)/abs(H),axis=1)
 gain1=np.min((A+.05)/abs(H),axis=1)
 return (w[1::2].sum(),-w[::2].sum(),abs(Z).max(),Z.real.min(),gain0,gain1)
if __name__=='__main__':
 for base in [0,1.e-3,.01,.1,1.,10.]:
  t=angles(freq,base)
  w=weight(freq,t)
  print(base,np.round(t[[0,1,2,-3,-2,-1]],5),w[1::2].sum(),-w[::2].sum())
  if base!=0:
   for L in [1000.,10000.,100000.]:
    if L<=t[-2]:continue
    tt=t.copy();tt[-1]=L
    print(L,calc(freq,tt))

