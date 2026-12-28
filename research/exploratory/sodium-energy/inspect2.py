from data import *
import pickle,statistics as st,math
q=pickle.load(open('curves.p','rb'))
e,g=({int(i)-2:{k:float(v) for k,v in r.items()} for i,r in read(n) if int(i)>2} for n in [20,22])
def estimates():
 for off,cap,vol,ene,z,shift in [(0,'B','B','G',.65,5),(100,'E','D','I',.66,3)]:
  print('arm',off)
  vals={}
  for idx in range(off,off+100):
   c,v=q[2*idx:2*idx+2]
   n=idx-off+1
   reset=[i+1 for i,(x,y) in enumerate(zip(c,c[1:])) if y<x]
   j=reset[0]
   energy=sum((y-x)*(a+b)/2 for x,y,a,b in zip(c[j:],c[j+1:],v[j:],v[j+1:]))
   vals[n]=(c[-1],energy,energy/c[-1],c[j-1],c[-1]/c[j-1]*100)
  for k in range(1,8):
   dif=[abs(x[0]-e[n+k][cap]) for n,x in vals.items()]
   print('offset',k,sum(t<1e-5 for t in dif),round(max(dif),5),round(st.mean(dif),6))
  for k in range(-1,5):
   dif=[abs(x[1]-g[n+k][ene]/z) for n,x in vals.items() if 1<=n+k<=101]
   dv=[abs(x[2]-g[n+k][vol]) for n,x in vals.items() if 1<=n+k<=101]
   print('energyoffset',k,sum(t<.05 for t in dif),round(max(dif),6),round(st.mean(dif),6),max(dv))
  for n,x in vals.items():
   if abs(e[n+shift][cap]-x[0])>1e-5: print('out',n,x,e[n+shift][cap])
  yield {n+shift-3:v for n,v in vals.items()}
if __name__=='__main__':
 a,b=estimates()
 for d in (a,b):
  for start in (3,4):
   ks=[start,20,50,100]
   L=U=A=S=neg=pos=0
   misses=[]
   for i,(c,w,v,*_) in d.items():
    if not start<=i<=100:continue
    S+=w
    if i in ks:A+=w;continue
    p=max(k for k in ks if k<i);q=min(k for k in ks if k>i)
    l,u=sorted([d[p][2],d[q][2]])
    L+=c*l
    U+=c*u
    if v<l or v>u: misses.append((i,max(1-v/l,v/u-1)))
   print('energyVsBounds',start,S,L+A,U+A,len(misses),sorted(misses,key=lambda t:-t[1])[:4])
