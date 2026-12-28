from rehm import *
import time,hashlib
def get(pair):
 name,size=pair
 p=Path(name)
 p.parent.mkdir(exist_ok=True,parents=True)
 for i in range(4):
  try:
   data=p.read_bytes() if p.exists() else fetch(name)
   if len(data)!=size:raise ValueError('size '+name)
   if not p.exists():p.write_bytes(data)
   return hashlib.sha256(data).hexdigest(),str(size),name
  except Exception as e:
   print(i,name,e,flush=True)
   if i==3:raise
   time.sleep(2**i)
files=[]
for folder in ('4_20Cel','3_30Cel','2_35Cel'):
 if not Path('OCV-'+folder+'.dav').exists():ls('OCV/'+folder+'/')
 for f in et.parse('OCV-'+folder+'.dav').iter('{DAV:}response'):
  path=f.find('{DAV:}href').text.split('(2025)/')[-1]
  if '/CY_' in path and path.endswith('.txt'):files.append((path,int(f.find('.//{DAV:}getcontentlength').text)))
print(files,flush=True)
with concurrent.futures.ThreadPoolExecutor(3) as pool,open('additional.tsv','w') as out:
 for row in pool.map(get,files):
  print('\t'.join(row),file=out,flush=True)
