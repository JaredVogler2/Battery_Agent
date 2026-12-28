from data import *
import pickle,statistics
q=pickle.load(open('curves.p','rb'))
e,g=({int(i)-2:{k:float(v) for k,v in r.items()} for i,r in read(n) if int(i)>2} for n in [20,22])
for off,cap,vol,ene,z in [(0,'B','B','G',.65),(100,'E','D','I',.66)]:
 print('arm',off)
 for idx in range(off,off+100):
  c,v=q[2*idx:2*idx+2]
  n=idx-off+1
  reset=[i+1 for i,(x,y) in enumerate(zip(c,c[1:])) if y<x]
  if len(reset)!=1 or len(c)!=len(v):
   print('oops',n,len(reset),reset[:5],len(c),len(v),c[-1],v[-1]);continue
  j=reset[0]
  energy=sum((y-x)*(a+b)/2 for x,y,a,b in zip(c[j:],c[j+1:],v[j:],v[j+1:]))
  controls=[(e[n+i][cap],g[n+i-2].get(ene,0)/z) for i in (2,3)]
  if n in (1,2,3,4,5,15,20,45,50,95,99,100):print(n,*map(lambda x:round(x,5),[c[j-1],v[j-1],c[j],v[j],c[-1],v[-1],energy,energy/c[-1]]),controls,g[n][vol],g[n+1][vol])
