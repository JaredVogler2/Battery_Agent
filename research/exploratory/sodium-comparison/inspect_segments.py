from PIL import Image
import numpy as np
im=np.array(Image.open('scale-000.png'),dtype=int); f=im[...,2]-im[...,0]
peaks=lambda row: [(i+1,int(abs(r).max()))for i,r in enumerate(row)]
for j in (0,1):
 print('row',j)
 x0=106 if j==0 else 509
 for i in range(6):
  x=int(x0+28.6*i)
  print(i,x,[f[y1:y2,x+a:x+b].max().item() for y1,y2,a,b in [(381,387,6,17),(389,400,0,7),(389,400,16,24),(401,408,6,17),(410,422,-3,5),(410,422,15,23),(423,431,5,17)]])
