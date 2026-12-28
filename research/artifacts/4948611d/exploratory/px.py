import numpy as np
from PIL import Image
im=np.array(Image.open('foss.jpg')).astype(int)
r,g,b=im.transpose(2,0,1)
def dat():
 for cond in ((r<125)&(g<115)&(b<120)&(r-g<70),(r-g>90)&(r>130)):
  for x in range(432,569,4):
   yy=np.where(cond[87:188,x])[0]+87
   print(x,yy.tolist(),end=' ')
  print()
dat()
