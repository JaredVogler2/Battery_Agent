import numpy as np
from PIL import Image
im=np.array(Image.open('foss.jpg')).astype(int)
r,g,b=im.transpose(2,0,1)
for cond in ((r<125)&(g<115)&(b<120)&(r-g<70),(r-g>90)&(r>130)):
 d={x:np.where(cond[87:188,x])[0]+87 for x in range(461,565)}
 print('missing',[x for x,v in d.items() if len(v)==0])
 w=[(476,498),(517,539)]
 for s in [0,2,4,6,8,10,12,14]:
  a=[]
  for shift in range(-s,s+1):
   m=[np.array([np.median(d[x+shift]) if len(d[x+shift]) else 169 for x in range(l,h)])-86 for l,h in w]
   a.append([(m[0]+ds*2).sum()/(m[1]-ds*2).sum() for ds in [-1,0,1]])
  print(s,np.min(a),np.max(a),a[s][1])
