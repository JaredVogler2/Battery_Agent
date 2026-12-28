from p import f,y,t,C,np,linprog,get
f,a=get('2a')
x=np.log(a/a[0])
u=t[None,:]**2
G=np.diff(.5*np.log((u+f[:,None]**2)/(u+f[0]**2)),axis=1)
G[:,-1]=-.5*np.log((u[0,-2]+f**2)/(u[0,-2]+f[0]**2))
def run(mode,K):
 n=C.shape[1]; b=np.ones(len(f))
 B=np.column_stack((b,360*f))[:,:mode]
 m=np.c_[C,B,0*b];g=np.c_[G,np.zeros_like(B),b]
 q=np.log(K)
 r=linprog(np.r_[np.zeros(n+mode+1),1],np.r_[np.c_[m,-b],np.c_[-m,-b],np.c_[g,0*b],np.c_[-g,0*b]],np.r_[y,-y,x+q,-x+q],bounds=[(0,1)]*n+[(None,None)]*(mode+1)+[(0,None)])
 if not r.success:print(K,r.message);return
 w,z,l,r2=np.split(r.ineqlin.marginals,4)
 ph,amp=w-z,l-r2
 print(mode,K,round(r.fun,7),[(j,round(float(z),5)) for j,z in enumerate(np.r_[ph,amp]) if abs(z)>1e-9])
 print(np.round(t[np.flatnonzero(np.diff(np.r_[0,(r.x[:n]>.5).astype(float),0])!=0)],5))
for m in [0,1,2]:
 for k in [1.1175,1.12,1.13,1.15,1.20,1.4,2.]:run(m,k)
