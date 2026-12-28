from data import *
import re,pickle,array
def values():
 q,cols,_=itertools.islice(read(21),3)
 curves=[array.array('d') for _ in _[1]]
 keys=list(_[1].keys())
 rows=[3]*len(keys)
 names={k.encode():i for i,k in enumerate(keys)}
 rx=re.compile(rb'<c r="([A-Z]+)([0-9]+)"[^>]*><v>([^<]*)</v></c>')
 with x.open('xl/worksheets/sheet21.xml') as f:
  b=b''
  while chunk:=f.read(2**20):
   b+=chunk
   end=b.rfind(b'</row>')+6
   for k,i,v in rx.findall(b[:end]):
    i=int(i)
    if i<=3: continue
    pos=names[k]
    if rows[pos]+1!=i:print('gap',k,rows[pos],i)
    rows[pos]=i
    curves[pos].append(float(v))
   b=b[end:]
 return curves
if __name__=='__main__':
 out=values()
 with open('curves.p','wb') as f:pickle.dump(out,f)
 print('sizes',min(map(len,out)),max(map(len,out)),sum(map(len,out)))
