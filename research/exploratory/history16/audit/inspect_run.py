from cold import *
ids=set()
for m,c,s,t,v,i,cq,q,cy,samples in source():
 if ('large',100) not in samples or c in ids:continue
 ids.add(c)
 ix=np.flatnonzero(abs(i)>.05)
 groups=np.split(ix,np.where(np.diff(ix)>1)[0]+1)
 a=groups[-2][0]; b=groups[-3][-1]
 print(c,s,'n',len(groups),'t',t[a]-t[b],'gap',max(np.diff(t[b:a])),'maxI',max(abs(i[b+1:a])))
 for j in [b,b+1,b+20,b+100,b+900,b+2000,b+7000,b+11000,b+18000,b+21000,a-1000,a-100,a-8,a-5,a-1,a,a+1,a+2,a+5,a+10,a+25,a+50,a+150,a+250]:
  print(j, *(round(f,7) for f in ((t[j]-t[a]),v[j],i[j],q[j]*3.6e6,cq[j]*3.6e6)))
 print('small')
 a=groups[2][0]; b=groups[1][-1]
 for j in [b,b+1,b+10,b+100,b+600,a-50,a-10,a-5,a-1,a,a+1,a+2,a+10,a+25,a+500]:
  print(j, *(round(f,7) for f in ((t[j]-t[a]),v[j],i[j],q[j]*3.6e6,cq[j]*3.6e6)))
