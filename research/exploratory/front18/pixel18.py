import numpy as np
from PIL import Image
im=np.asarray(Image.open('ao5c04052_0006.jpg')).astype(int)
print(im.shape)
r,g,b=im.transpose(2,0,1)
m=(r>165)&(b>165)&(g<120)
u=(r<140)&(g<155)&(b>155)&(b-r>70)
for a in [m,u]:
 for i in range(388,679,10):
  yy,xx=np.nonzero(a[278:491,i:i+10])
  if len(xx)>0:print(i,(int(yy.min()+278),int(yy.max()+278)),end=' ')
 print()
for x in [392,393,394,395,400,401,402,666,667,668,669,670,671,672]: print(x,[(int(y+270),int(r[y+270,x]))for y in np.flatnonzero(r[270:490,x]<150)][:10])
