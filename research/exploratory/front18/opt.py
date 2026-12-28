import mpmath as mp
mp.mp.dps=35
g=[(mp.mpf('551.5')-v)*100/432 for v in [502,371.5,308.5,252.5,168.5,130.5]]
for ts,y,x0 in [([1,2,24],[g[0],g[1],g[-1]],.822),([2,4,12,24],g[1:3]+g[-2:],.853),([2,6,12,24],g[1:2]+g[-3:],.846),([2,6,12,24],[57,88,125,135],.868)]:
 if len(ts)==3:
  b=0
  x,a,e=mp.findroot(lambda x,a,e:tuple(a*(1-x**t)-v-j*e for t,v,j in zip(ts,y,[1,-1,1])),(x0,106,7.4))
 else:
  x,a,b,e=mp.findroot(lambda x,a,b,e:tuple(b+a*(1-x**t)-v-j*e for t,v,j in zip(ts,y,[-1,1,-1,1])),(x0,90,22,2))
 print(ts, 'x,a,b,e',x,a,b,e)
 print('at',[(i,float(b+a*(1-x**i))) for i in [1,2,4,6,12,24]])
