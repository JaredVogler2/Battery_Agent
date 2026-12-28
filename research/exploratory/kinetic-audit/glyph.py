exec(open('segment.py').read().split('for i in range(16)')[0])
from hashlib import sha256
read = {}
for i in range(16):
 y=65+i*30
 for j,(a,b) in enumerate(labels):
  for k,glyph in enumerate(glyphs(img.crop((a,y,b,y+28)))):
   read[(i,j,k)]=sha256(glyph.tobytes()).hexdigest()[:10]
print(len(set(read.values())))
templates={(1,3,3):'5',(0,0,0):'6',(0,0,1):'5',(0,0,2):'0',(0,2,1):'.',(0,2,2):'9',(0,2,3):'7',(0,3,3):'4',(0,3,4):'2',(0,4,0):'1',(0,4,1):'3',(1,4,1):'8',(0,5,4):'E',(0,5,5):'-'}
lookup={read[k]:v for k,v in templates.items()}
s = ''
for i in range(16):
 cells=[]
 for j in range(7):
  cells.append(''.join(lookup.get(v,'?') for (a,b,c),v in read.items() if a==i and b==j))
 print(cells)
 s+=' '.join(cells)+'\n'
print(sha256(s.encode()).hexdigest())
