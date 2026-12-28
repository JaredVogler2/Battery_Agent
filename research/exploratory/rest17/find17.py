import csv,itertools,glob,numpy as np
def timer(x):
 h,m,s=x.split(':')
 return float(h)*3600+float(m)*60+float(s)
def profile(p):
 if 'monikes' in p:
  r=csv.reader(open(p));next(r)
  groups=itertools.groupby(r,lambda x:x[1])
  def get(r):return (float(r[2])/1e3,float(r[4]))
 else:
  r=csv.reader(open(p,encoding='latin1')); next(x for x in r if x and x[0]=='Time Stamp');next(r)
  groups=itertools.groupby((x for x in r if x[2]!='MSG'),lambda x:(x[7],x[1],x[2]))
  def get(r):return (timer(r[4]),float(r[9]))
 for k,group in groups:
  a=np.array([get(r) for r in group])
  print(k,len(a),np.round([a[0,0],a[-1,0]-a[0,0],np.median(a[:,1]),np.max(abs(a[:,1])),np.max(np.diff(a[:,0]),initial=0)],4))
p=sorted(glob.glob('monikes/*csv'))[1]
profile(p)
profile('../a123/652727/300k km case/Cycle 0/950_HPPC.csv')
