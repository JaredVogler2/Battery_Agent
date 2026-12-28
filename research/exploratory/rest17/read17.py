from rest_records import *
from collections import Counter
import pickle
rows=list(sodium(Path('monikes')))+list(lfp(Path('../a123')))
print(Counter((r['source'],r['direction'],r['load'],r.get('skip','ok')) for r in rows))
with open('rests.pkl','wb') as f:pickle.dump(rows,f)
