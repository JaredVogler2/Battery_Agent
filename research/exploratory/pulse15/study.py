from fit15 import *
for tg in [[.15,.5,1.1,2,5.2,10],[.3,1,2,5],[.2,.5,1,2,5,10],[.15,.4,1.1,2,4.5,8,15],[.2,.5,1.,1.8,4,6,9],[.3,.7,1.4,4,8]]:
 for b in [2.5]:
  z=[]
  for grid in ['g0.txt','g1.txt']:
   f=np.loadtxt(grid)
   for t in [.01,.1,1,5]:
    idx=pick(f,t,tg);u=(2*np.pi)*f[idx]*t
    d,w=solve(u,b);z.append(round(100*d,3))
  print(tg,b,z,flush=True)
