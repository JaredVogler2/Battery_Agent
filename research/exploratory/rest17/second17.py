from rest_forecast import *
import pickle
data=pickle.load(open('rests.pkl','rb'))
val=transfer(data)
for k,bb in groups(val,'source','cell'):
 print(k,bb[0]['lag'],bb[0]['coef'],summary(bb,('fitted','triple')),flush=True)
out=tables(data)
verify(out,True)
verify({'design':list(design_table())},True)
