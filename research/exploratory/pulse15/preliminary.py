import pickle
from collections import Counter
from pathlib import Path
from impedance_pulses import *
allrows=[]
for p in ('HAKADI.pkl','CY.pkl'):
 if Path(p).exists():
  with open(p,'rb') as fi:
   rr,C,S,w=pickle.load(fi)
  allrows+=rr
  print(p,Counter([k[0] for k in C]),Counter([k[0] for k in S]),len(w))
  for (ms,hz),(a,b,d,l) in w.items():print(ms,float(d),round(min(hz),4),round(max(hz),3))
def select(kind,ms):
 return [r for r in allrows if r['kind']==kind and r['ms']==ms and r['T']>0]
def mae(rr,kind):
 return np.mean([abs(r[kind]-r['z']) for r in rr])
if __name__=='__main__':
 for ms in (10,100):
  for model in ['HAKADI','HAIDI','CY']:
   R=[r for r in select('small',ms) if r['model']==model]
   if not R:continue
   cell=min(r['cell'] for r in R)
   A=[r for r in R if r['cell']==cell]
   B=[r for r in R if r['cell']!=cell]
   f=min(A[0]['f'],key=lambda k:np.mean([abs(nearest(r['f'],r['x'],k)-r['z']) for r in A]))
   print(ms,model,len(R),min(r['n'] for r in R),max(r['n'] for r in R),f,np.mean([abs(nearest(r['f'],r['x'],f)-r['z']) for r in B]),mae(B,'six'),mae(B,'angular'))
