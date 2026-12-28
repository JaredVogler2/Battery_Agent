import pickle
from pulse_history import *
from collections import Counter
rows=pickle.load(open('archive.pickle','rb'))
K=[r for r in rows if 'pair' in r]
OK=[r for r in K if r['status']=='ok']
def show(rows,keys=('model','T','ms','clock','pair')):
 for k,rr in groups(rows,*keys):
  ok=[r for r in rr if r['status']=='ok']
  if not ok:print(k,len(rr),'NONE');continue
  def a(key):return np.array([r['stats'][key] for r in ok])
  d=a(('down',0,1000)); u=a(('up',0,1000))
  print(*k, len(rr),len(ok),'|',np.round(np.percentile(d,[0,50,100]),3),'|',*[int(sum(d>x)) for x in (0,.5,1,2,5)],'|',*[int(sum(a(('down',e,M))>1)) for e,M in [(0,0),(0,5000),(1,1000),(5,1000),(5,5000)]],'|',int(sum(u>1)),'|',np.round(max(a('down_penalty')),4))
if __name__=='__main__':
 print(Counter(r['status'] for r in rows))
 show([r for r in K if (r['pair'] in ('1-3','short') and (r['ms']==100 and r['clock']=='nearest' or r['T']==10))])
 print('coverage',Counter((r['model'],r['T'],r['pair']) for r in K if r['ms']==100 and r['clock']=='nearest' and r['status']!='ok'))
