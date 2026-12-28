from rehm import *
import csv,itertools
name='OCV/6_25Cel/CY_18650-12P-Na_MJBRe056_%20GITT_C10_1C_25Cel.txt'
p=Path(name)
p.parent.mkdir(parents=True,exist_ok=True)
if not p.exists():p.write_bytes(fetch(name))
with p.open(encoding='latin1') as f:
 for l in f:
  if l.startswith('~Time['):
   print(l.strip());break
  if 'Battery serial' in l or 'Testplan' in l or 'Capacity' in l:print(l.strip())
 rows=[]
 for k,rs in itertools.groupby(csv.reader(f,delimiter='\t'),key=lambda r:r[6:8]):
  r=list(rs)
  rows.append((k,len(r),round(float(r[-1][3]),4),round(float(r[len(r)//2][9]),4)))
 print(len(rows))
 for i,r in enumerate(rows):
  if i>4 and rows[i][0]==rows[i-2][0] and abs(rows[i][2]-rows[i-2][2])<.01:continue
  print(i,*r)
