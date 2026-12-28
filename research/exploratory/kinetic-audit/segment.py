from ocr import *
import numpy as np,itertools
def glyphs(box):
 ar=np.array(box)<128
 for nonzero,indices in itertools.groupby(range(ar.shape[1]),lambda k:ar[:,k].any()):
  if nonzero:
   idx=list(indices)
   s=ar[:,idx]
   yield s[s.any(axis=1)]
for i in range(16):
 y=65+i*30
 print(i,[','.join(str(x.shape[1]) for x in glyphs(img.crop((a,y,b,y+28)))) for a,b in labels])
