from get import *
import os
block=24*1024**2
start=time()
def fetchblock(item):
 i,x=item
 name,n=files[i];p=Path(name)
 end=min(n,x+block);marker=Path(f'block{i}-{x}')
 if marker.exists():return
 for j in range(5):
  try:
   req=ur.Request(base+'GEIS_RDC/'+name,headers={'X-Requested-With':'XMLHttpRequest','Range':f'bytes={x}-{end-1}'})
   with ur.urlopen(req,timeout=120) as data:
    if data.headers.get('Content-Range')!=f'bytes {x}-{end-1}/{n}':raise ValueError(str(data.headers)[:450])
    part=data.read()
   if len(part)!=end-x:raise ValueError(len(part))
   with p.open('r+b') as sink:
    sink.seek(x);sink.write(part)
   marker.write_text(hashlib.sha256(part).hexdigest())
   print(name,x,end,round(time()-start,1),flush=True)
   return
  except Exception as exc:
   print(i,x,str(exc),flush=True)
   if j==4:raise
   sleep(3**(j+1))
def run():
 allitems=[]
 for i in [2,1,0]:
  name,n=files[i];p=Path(name)
  if p.exists() and p.stat().st_size<n:
   with p.open('rb') as fi:
    for y in range(p.stat().st_size//block):
     Path(f'block{i}-{y*block}').write_text(hashlib.sha256(fi.read(block)).hexdigest())
  with p.open('ab') as fp:fp.truncate(n)
  chunks=list(range(0,n,block))
  for y in [chunks[-1],chunks[-2],*chunks[:-2]]:
   allitems.append((i,y))
 with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:list(pool.map(fetchblock,allitems))
 for name,n in files:print(name,hashlib.file_digest(Path(name).open("rb"),"sha256").hexdigest(),flush=True)
if __name__=='__main__':run()
