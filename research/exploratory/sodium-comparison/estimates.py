from readraw import *
from math import fsum
v=extract('aed4045_data_s1.xlsx',4,('Q','R','S','T','AB','AC','AD','AE','AF','AG'))
def integrate(x,y,start,amount):
 g=[(v[x][j],v[y][j])for j in range(start,max(v[x])+1)]
 w=0
 for (q,a),(h,b) in zip(g,g[1:]):
  if h>amount:
   w+=(amount-q)*(a+(b-a)*(amount-q)/(h-q)/2);break
  w+=(h-q)*(a+b)/2
 return w
for cap in [109.4327,200]:
 print(cap,integrate('Q','R',4709,cap),integrate('S','T',6443,cap))
s=[0,0];H=[]
for i in range(4,204):
 q=[v[k][i]for k in ['AC','AF']]; u=[v[k][i]for k in ['AD','AG']]
 s=[n+t*(100/e-1)for n,t,e in zip(s,q,u)]
 H.append((s[1]-s[0]+q[1]-q[0],i-3))
 if i-3 in [1,2,3,4,10,20,50,100,150,200]:print(i-3,round(q[1]-q[0],3),[round(a,3)for a in s],H[-1])
print('max',max(H),'min',min(H),'CE>100',[sum(v[k][i]>100 for i in range(4,204))for k in ['AD','AG']])
P=4*96485.33212/3.6/(22.98977*4+55.845+15.999*4)*15/85
def profile(b):
 A=0.;h=[]
 for i in range(4,204):
  n=v['AF'][i]*100/(v['AG'][i]+b)-v['AC'][i]*100/(v['AD'][i]-b)
  h.append(A+n)
  A+=n-v['AF'][i]+v['AC'][i]
 return h
print('P',P)
for b in [0,.005,.01,.025,.05,.06]:
 d=profile(b);print('b',b,'max',max(d),'idx',1+d.index(max(d)), 'first above',next((i+1 for i,x in enumerate(d)if x>P),None),'n',sum(x>P for x in d))
l,h=0,.1
for i in range(65):
 m=(l+h)/2
 if max(profile(m))>P:l=m
 else:h=m
print('threshold',l,h,' at',profile(h).index(max(profile(h)))+1)
for col in ['AC','AD','AF','AG']:
 a=[v[col][k] for k in range(4,204)]
 print(col,min(a),max(a),max(abs(t-round(t,4))for t in a))
