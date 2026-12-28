from pr import *
def build(G=5,tol=1,minutes=81):
 import contextlib, io
 with contextlib.redirect_stdout(io.StringIO()):
  fit=get(G,tol)
 p=fit.__closure__[-1].cell_contents.x
 s=1 if G==1 else -1
 rates=p[:2 if G==1 else 3]
 active=np.array([0,1,2,4] if G==1 else [0,2,3,4,5])
 ts=np.r_[t[active],minutes/60]-(G==1)
 f=lambda k:gammainc(G,k*ts)
 der=lambda k:ts**G*np.exp(-k*ts)
 matrix=np.array([np.r_[f(k),1.] for k in rates]+[np.r_[der(k),0.] for k in rates]+([np.ones(len(ts)+1)] if G==1 else []))
 v=np.linalg.solve(matrix[:,list(range(len(ts)-1))+[-1]],-s*matrix[:,-2])
 weights=np.zeros(6);weights[active]=v[:-1]
 d=lambda x:np.dot(der(x),np.r_[v[:-1],s])
 grid=np.geomspace(.01,10,40)
 roots=[brentq(d,i,jj) for i,jj in zip(grid,grid[1:]) if d(i)*d(jj)<0]
 val=-weights@y-tol*np.abs(weights).sum()-100*v[-1]
 return np.r_[weights,v[-1]],roots,val*s
if __name__=='__main__':
 for tol in [1,1.25,1.5]:
  for G in [1,5]:
   print(tol,G,build(G,tol))
