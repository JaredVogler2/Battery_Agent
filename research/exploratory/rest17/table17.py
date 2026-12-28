from rest_diffusion import *
from collections import Counter
import pickle
a=pickle.load(open('others17.pkl','rb'))
b=pickle.load(open('rehm17.pkl','rb'))
print(Counter((r['source'],r['load'],r['status']) for r in a+b if r['ahead']==1000))
out=tables(a,b)
verify(out,True)
for r in out['diffusion_external']+out['diffusion_commercial']:
 print(r['source'],r.get('load',''),r['n'],r['rest'],r['ahead'],*(round(r[k],4) if r[k]!='' else 'NA' for k in RULES+('fitted',)))
