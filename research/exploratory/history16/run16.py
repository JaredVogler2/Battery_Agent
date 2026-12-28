from pulse_history import *
import pickle
from collections import Counter
from inspect16 import subset
rows=[]
for ix,record in enumerate(subset(temps=[10,20,25,30,35,45])):
 rows+=list(score(*record))
 if ix%50==0:print(ix,len(rows),flush=True)
print(Counter(r['status'] for r in rows))
with open('archive.pickle','wb') as f:pickle.dump(rows,f)
