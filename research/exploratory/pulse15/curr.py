from mc import *
hz,x,y=[f[g][0,:] for g in f[mc[2]][:].ravel()]
t,v,I,*rest=[f[g][0,:] for g in f[mc[471]][:].ravel()]
t=(t-t[0])*3600
if __name__=='__main__':
 print(np.array([hz,x,y])[:,::10])
 z=np.flatnonzero(np.abs(I)>.05)
 print(len(z),np.mean(np.diff(t)[0:350]))
 for g in np.split(z,np.flatnonzero(np.diff(z)>1)+1)[:24]:
  a,b=g[0],g[-1]
  print(a,b,round(t[a],3),round(t[b]-t[a],3), round(t[a]-t[a-1],4),np.percentile(I[g],[1,50,99]), np.round(np.diff(t[a-1:a+5]),5))
