from pypdf import PdfReader
from pathlib import Path
import numpy as np
from PIL import Image
from io import BytesIO
import statistics
reader=PdfReader('nz3c02075_si_001.pdf')
def im(page):
 obj,=reader.pages[page-1]['/Resources']['/XObject'].values()
 q=obj.get_object()
 print(q['/Subtype'],q['/Width'],q['/Height'])
 return Image.open(BytesIO(q.get_data())).convert('RGB')
def seg(pic):
 def score(x,y,w,h):
  def f(xx,yy):
   r,g,b=pic.getpixel((xx,yy));return b-r
  if w>h:return statistics.median(max(f(i,j)for j in range(y-h,y+h+1))for i in range(x-w,x+w+1))
  return statistics.median(max(f(i,j) for i in range(x-w,x+w+1))for j in range(y-h,y+h+1))
 for cx in [115,145,174,202,231,260,518,545,572,600,626,652]:
  pts=[score(cx,y,5,3)for y in [383,405,426]]+[score(cx+u,y,3,5)for y in [394,416]for u in [-9,9]]
  print(cx,pts,''.join('1'if t>=50 else '0'for t in pts))
if __name__=='__main__':
 seg(im(24))
 v=np.asarray(im(5),dtype=int);print(np.where((v.max(2)<45).sum(1)>800))
 for x in [299,447,595,743,891,1039]:print(x,np.flatnonzero((v[:,x,0]-v[:,x,2])>40)[0])
