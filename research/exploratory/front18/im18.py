from PIL import Image
from scipy.ndimage import label,find_objects,binary_erosion
import numpy as np
v=np.asarray(Image.open('image11.tiff').convert('RGB')).astype(int)
r,g,b=v.transpose(2,0,1)
print(v.shape)
red=(r>150)&(g<100)&(b<100)
for i in range(1,6):
 l,n=label(binary_erosion(red,structure=np.ones((i*2+1,i*2+1))))
 if 0<n<16:print(i,n,find_objects(l))
dark=(r<80)&(g<80)&(b<80)
print([(int(i),int(dark[i].sum())) for i in dark.sum(1).argsort()[-8:]])
print([(int(i),int(dark[:,i].sum())) for i in dark.sum(0).argsort()[-8:]])
