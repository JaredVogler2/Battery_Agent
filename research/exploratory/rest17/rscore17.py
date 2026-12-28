from rest_diffusion import *
import pickle
h=list(score(rehm(Path('../pulse15'))))
pickle.dump(h,open('rehm17.pkl','wb'))
print('read',len(h),flush=True)
e=list(score(archive(sodium(Path('monikes'),True))))+list(score(archive(lfp(Path('../a123'),True))))
pickle.dump(e,open('others17.pkl','wb'))
print('read',len(e),flush=True)
