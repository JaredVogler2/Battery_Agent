from pathlib import Path
import rehm, time, hashlib, concurrent.futures
from xml.etree import ElementTree as et
paths = sorted([el.text.split('(2025)/')[-1] for f in Path('.').glob('OCV-*.dav') for el in et.parse(f).iterfind('.//{DAV:}href') if el.text.endswith('.txt') and 'CY_' not in el.text],key=lambda x:(x.split('/')[-1].split('MRe')[1].split('_GITT')[0],x))
assert len(set(paths))==48
def download(name):
 path=Path(name)
 for attempt in range(4):
  try:
   data=path.read_bytes() if path.exists() else rehm.fetch(name)
   assert b'~Time[h]' in data[:8000] and len(data)>1000000
   if not path.exists():path.write_bytes(data)
   print(path.name,len(data),flush=True)
   return '\t'.join((hashlib.sha256(data).hexdigest(),str(len(data)),name))
  except Exception as exc:
   print(name,repr(exc),flush=True)
   if attempt==3: raise
   time.sleep(1+attempt)
with concurrent.futures.ThreadPoolExecutor(4) as p:
 rows=list(p.map(download,paths))
Path('chemistry.tsv').write_text('\n'.join(sorted(rows,key=lambda x:x.split('\t')[-1]))+'\n')
