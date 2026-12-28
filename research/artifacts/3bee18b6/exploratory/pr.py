from ep import *
from scipy.optimize import root
def get(G=5,tol=1):
 # vector [rates, masses, baseline P]
 def data(p,times):
  d=np.array(times)-(G==1)
  return (gammainc(G,np.outer(d,p[:3]))@p[3:] if G==5 else p[-1]+gammainc(G,np.outer(d,p[:2]))@p[2:4])
 def eq(p):
  v=data(p,t)-y
  return (np.r_[v[[0,2,3,4,5]]-tol*np.array([1,1,-1,1,-1]),sum(p[3:])-100] if G==5 else np.r_[v[[0,1,2,4]]-tol*np.array([-1,-1,1,-1]),sum(p[2:])-100])
 p=root(eq,[.212,.71,3.34,8.3,40.8,50.9] if G==5 else [.155,3.05,68.1,21.43,10.46],tol=1e-13)
 if np.max(abs(eq(p.x)))>1e-7: print('error',p.message)
 print(G,p.x,data(p.x,t)-y)
 return lambda m:data(p.x,np.array(m)/60)
if __name__=='__main__':
 m=np.arange(60,3000)
 p,e=get(1),get(5)
 v=p(m)-e(m)
 print(np.argmax(v)+60,v.max(),np.argmin(v)+60,v.min())
 for n in [60,65,70,74,77,78,79,80,81,82,83,84,85,90,100,120,145,180,200,210,240,360,550,700,720,900,1440]:
  print(n,p(n),e(n),p(n)-e(n))
