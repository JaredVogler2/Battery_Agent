from explore import *
f,h=get("2b"); y=-h
t=np.r_[0.,np.geomspace(.00001,100000,1800),np.inf]
C=np.diff(np.rad2deg(np.arctan(t[None,:]/f[:,None])),axis=1)
for mode in range(3):
 n=C.shape[1]
 B=np.column_stack((np.ones(len(f)),360*f))[:,:mode]
 m=np.c_[C,B]
 r=linprog(np.r_[np.zeros(n+mode),1],np.r_[np.c_[m,-np.ones(len(f))],np.c_[-m,-np.ones(len(f))]],np.r_[y,-y],bounds=[(0,1)]*n+[(None,None)]*mode+[(0,None)])
 w=r.ineqlin.marginals[:len(f)]-r.ineqlin.marginals[len(f):]
 print(mode,r.fun,r.x[n:],[(j,round(float(z),6)) for j,z in enumerate(w) if abs(z)>1e-9])
 print('switches',t[np.flatnonzero(np.diff(np.r_[0,r.x[:n],0])!=0)])

