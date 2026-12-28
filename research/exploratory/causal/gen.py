from probe import *
from scipy.optimize import root
from scipy.optimize._numdiff import approx_derivative
def test(e,r,J,v0,report=True):
 idx=[list(freq).index(k) if k!=2 else 11 for k in J]
 f=np.array([.01,.02,.02,*freq[idx]]);s=1j*f
 L=((1-e)/(A[0,idx]+e))**2
 g=((1+e)/(A[1,1]-e))**2
 m=np.r_[r,r,1,np.ones(len(J))]
 B=np.zeros((len(J)+1,len(s)))
 B[-1,:2]=[g,-1.]
 B[:-1,2]=-L
 B[:-1,3:]=np.eye(len(J))
 def K(par):
  R,t,W=par
  z=1+s*m*R+s*W/(t+s)
  return B@(abs(z)**2)
 def dk(p):
  R,t,W=p
  z=1+s*m*R+s*W/(t+s)
  return B@(2*(np.array([s*m,-s*W/(t+s)**2,s/(t+s)]).T*z[:,None].conj()).real)
 if len(J)==2:fn=K
 else:fn=lambda p:np.r_[K(p),np.linalg.det(dk(p)[:,:2])]
 v=root(fn,v0,tol=1e-11).x
 R,T,W=v;weights=np.linalg.lstsq(dk(v).T,np.r_[0,0,1],rcond=None)[0]
 q=weights@B
 dia=np.abs(1+1j*freq*(np.array([R,r*R])[:,None]+W/(T+1j*freq)))
 gains=np.amax((A-e)*dia,axis=1)
 viol=gains-np.amin((A+e)*dia,axis=1)
 if report:print(e,r,J,v,weights,viol)
 if min(weights)<0 or max(viol)>1e-6 or min(v)<0:return
 t=np.sort(np.r_[np.geomspace(.0000001,100000,601),T])
 z=1+s*W/(t[:,None]+s)
 for factor in (1.,0.):
  x=np.r_[1,1,np.ones(len(J)+1)*factor/r]
  a=q@(f*f*x*x)
  if a>=0:return
  b=z.imag@(f*x*q)
  H=((z*q)@z.conj().T).real-np.outer(b,b)/a
  if H.max()>1e-7:
   if report:print('max',factor,H.max())
   return
 print('PASS',e,r,J,*v,*weights,*gains)
 return v
if __name__=='__main__':
 for e,J,v in [(.05,[.8,2],[2.78,.628,6.21697]),(.075,[.8],[3.54,.526,3.77]),(.1,[.2,.8],[4.42,.376,1.78]),(.03,[.08,5],[2.25,1.22,14.885])]:
  test(e,20,J,v)
 for r in (5,6,8,10,12,15,25,40,100):
  for J in [[.8,2],[.8],[.5,.8],[.4,.8],[.4],[.2,.8],[.08,.8],[.08,.4],[.08,.2],[.08,2],[2],[.5],[.2],[.1,.8]]:
   if test(.05,r,J,[50/r,.65,max(0.5,8-40/r)],False) is not None:break
