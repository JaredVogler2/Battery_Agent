from impedance_pulses import *
import sys,pickle
keys=sys.argv[1:]
rows,c,seen,w=inputs('.',keys)
print(len(rows),len(c),len(seen),len(w))
for k in keys:
 for kind in ('small','charge','large'):
  for ms in TIMES:
   rr=[r for r in rows if r["model"]==k and r["kind"]==kind and r["ms"]==ms and r["T"]>0]
   if not rr:continue
   z=np.array([r['z'] for r in rr])
   v=lambda name:np.array([r[name] for r in rr])
   print(k,kind,ms,len(rr),min(v('n')),max(v('n')),np.round([z.min(),np.mean(z),z.max(),np.mean(v('six')-z),np.mean(100*abs(v('six')/z-1))],3),np.round([np.mean(abs(v(name)-z)) for name in ("six","angular","inverse","khz")],4))
with open(keys[0]+'.pkl','wb') as fi:pickle.dump((rows,c,seen,w),fi)
