from data import *
import pickle, statistics
q=pickle.load(open('curves.p','rb'))
e={int(i)-2:{k:float(v) for k,v in r.items()} for i,r in read(20) if int(i)>2}
P=2*96485.33212/(2*(22.98977+12.011)+4*15.999)/3.6*6.83/61.43
print(P)
for dc,de in [(0,0),(.005,.005),(.005,.1)]:
 C=0
 print('allow',dc,de)
 for i in range(1,104):
  r=e[i]
  ct0=100*r['E']/r['F'];ct1=100*r['B']/r['C']
  ca=100/(r['F']+de)-1;cb=100/(r['C']-de)-1
  z=C+(ca+1)*(r['E']-dc)-(cb+1)*(r['B']+dc)
  C+=ca*r['E']-abs(ca)*dc-cb*r['B']-abs(cb)*dc
  if i in (1,2,3,7,23,53,103):print(i,r['E']-r['B'],ct0-ct1,z,C)
def extract(k):
 x,y=q[2*k:2*k+2];j=next(i+1 for i,(a,b) in enumerate(zip(x,x[1:])) if a>b)
 return x[j:],y[j:]
def qr(t,p,d):
 x,y=t; a=next(k for k,v in enumerate(y) if v<=p+d);b=next(k for k,v in enumerate(y) if v<=p-d)
 return x[a-1]-.005,x[b]+.005
samples=[(extract(k-3),extract(k+99)) for k in range(4,101)]
for d in (0,.005,.02):
 stats=[]
 for i,(a,b) in enumerate(samples,4):
  intervals=[]
  for j in range(36,21,-1):
   p=j/10
   l,u=qr(a,p,d);m,n=qr(b,p,d)
   intervals.append((m-u,n-l,p))
  L=max(intervals);U=min(intervals,key=lambda x:x[1])
  stats.append((max(0,L[0]-U[1]),L[2],U[2],max(x[1] for x in intervals)-min(x[0] for x in intervals),i))
 print(d,min(stats),max(stats),max(x[3] for x in stats),sum(x[0]>P for x in stats))
 print('examples',stats[:2],stats[-2:])
