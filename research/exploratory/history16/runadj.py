from inspect16 import subset
from pulse_history import *
import pickle
A=[]
for rec in subset(['CY','HAKADI'],[10]):
 A.extend(z for z in score(*rec) if z['status']=='adjusted')
pickle.dump(A,open('adj.pickle','wb'))
