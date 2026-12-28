from impedance_pulses import *
import pickle,sys
r=inputs('.',sys.argv[1:])
print(len(r[0]),len(r[1]),len(r[2]),len(r[3]))
with open(sys.argv[1]+'2.pkl','wb') as fi:pickle.dump(r,fi)
