import pickle
from impedance_pulses import *
R,C,S,W=[],{},{},{}
for p in ["HAKADI2","CY2"]:
 with open(p+'.pkl','rb') as fi:r,c,s,w=pickle.load(fi)
 R+=r;C.update(c);S.update({k:1 for k in s});W.update(w)
if __name__=='__main__':
 for model in FILES:
  for ms in (10,100):
   large=[r for r in R if r['T']>0 and r['kind']=='large' and r['ms']==ms and r['model']==model]
   for k in [True,False]:
    A=[r for r in large if (r['gap']<1)==k]
    if not A:continue
    B=[r for r in A if r['counter'] and r['midpoint']]
    print(model,ms,'short' if k else 'long',len(A),sum(bool(r['offset']) for r in A),sum(bool(r['counter']) for r in A),len(B),[(key,round(float(np.mean([abs(r['six']-r[key]) for r in B])),3)) for key in ['z','midpoint','counter']] if B else '')

