from rest_forecast import *
import pickle
src=pickle.load(open('rests.pkl','rb'))
rows=list(evaluate(src))
print(Counter(r['status'] for r in rows))
pickle.dump(rows,open('scores.pkl','wb'))
