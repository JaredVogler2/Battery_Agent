from rehm import *
from time import time,sleep
import hashlib,sys
files=[(r.find('{DAV:}href').text.split('/')[-1],int(r.find('.//{DAV:}getcontentlength').text)) for r in et.parse('/workspace/scratch/transfer-search/GEIS_RDC.dav').iter('{DAV:}response') if r.find('{DAV:}href').text.endswith('.mat')]
def get(i):
 name,size=files[i]
 beg=time()
 p=Path(name)
 for offset in range(0,size,24*1024**2):
  end=min(size,offset+24*1024**2)
  target=p.stat().st_size if p.exists() else 0
  if target>=end:continue
  for j in range(5):
   try:
    req=ur.Request(base+'GEIS_RDC/'+name,headers={'X-Requested-With':'XMLHttpRequest','Range':f'bytes={target}-{end-1}'})
    with ur.urlopen(req,timeout=100) as data:
     if data.headers.get('Content-Range')!=f'bytes {target}-{end-1}/{size}':raise ValueError(str(data.headers)[:750])
     part=data.read()
    if len(part)!=end-target:raise ValueError(len(part))
    with p.open('ab') as sink:sink.write(part)
    print(name,end,size,round(time()-beg,1),flush=True)
    break
   except Exception as exc:
    print(exc,flush=True)
    if j==4:raise
    sleep(2**j)
 assert p.stat().st_size==size
 print(name,hashlib.file_digest(p.open('rb'),'sha256').hexdigest(),flush=True)
if __name__=='__main__':
 for i in sys.argv[1:]:get(int(i))
