from zipfile import ZipFile
from xml.etree import ElementTree as E
from collections import defaultdict
import re
def extract(file,n=4,cols=()):
 d=ZipFile(file); strings=[''.join(e.itertext())for e in E.fromstring(d.read('xl/sharedStrings.xml'))]
 rows=defaultdict(dict)
 with d.open(f'xl/worksheets/sheet{n}.xml')as f:
  for _,r in E.iterparse(f):
   if r.tag.endswith('}row'):
    for c in r:
     col=c.get('r').rstrip('0123456789')
     if cols and col not in cols:continue
     v=c.findtext('{*}v')
     if v:rows[col][int(r.get('r'))]=strings[int(v)]if c.get('t')=='s'else float(v)
    r.clear()
 return rows
if __name__=='__main__':
 r=extract('aed4045_data_s1.xlsx',4,('A','B','C','D','Q','R','S','T','U','V','W','X','Y','Z','AA','AB','AC','AD','AE','AF','AG'))
 for k,m in [('A','B'),('C','D'),('Q','R'),('S','T')]:
  print(k,len(r[k]),max(r[k]))
  p=0;begin=4
  for j,v in sorted(r[k].items()):
   if j<4:continue
   if v<p:
    print('decrease',j, p,'to',v,'V',r[m].get(j-1),r[m].get(j))
    begin=j
   p=v
  print('end',p,r[m][j])
 for a in ['U','V','W','X','Y','Z','AA','AB','AC','AD','AE','AF','AG']:
  print(a,[r[a].get(i)for i in range(1,9)])
