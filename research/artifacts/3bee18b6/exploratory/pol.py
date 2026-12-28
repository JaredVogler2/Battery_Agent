import numpy as np
from PIL import Image
im=np.array(Image.open('/workspace/scratch/front18/ao5c04052_0006.jpg')).astype(int)
r,g,b=im.transpose((2,0,1))
tests={'SHC25':(r>155)&(b>140)&(g<125),'SHC10':(r<140)&(g<160)&(b>145)&(b-r>65),'PVDF':(np.max(im,axis=2)<95)&(np.ptp(im,axis=2)<65),'CMC':(r>160)&(b<115)&(g<100)}
print([(x,r[492,x]) for x in range(45,331) if r[492,x]<170])
for n in [1,2,3,4,5,6,7,8,21,22,23,24,25,26,27,28]:
 x=round(37.8+10.4*n)
 dat=[300+np.nonzero(q[300:487,x-2:x+3])[0] for q in tests.values()]
 print(n,x,[(min(d),np.median(d),max(d)) if len(d) else () for d in dat])
