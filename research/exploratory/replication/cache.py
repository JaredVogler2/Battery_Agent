import urllib.request as u, re,hashlib,concurrent.futures as c, json,os,datetime
from pathlib import Path
def fetch(k,v):
 try:
  x=u.urlopen(v,timeout=20)
  print(k,x.status,x.url,x.headers.get("Content-Length"),flush=True)
  n=int(x.headers.get("Content-Length")or 0)
  meta=dict(url=v,final=x.url,status=x.status,headers=dict(x.headers),retrieved=str(datetime.datetime.now(datetime.timezone.utc)))
  if n<185000000:
   raw=x.read(185000000)
   meta.update(sha256=hashlib.sha256(raw).hexdigest(),size=len(raw))
   Path(k).write_bytes(raw)
  Path(k+'.source.json').write_text(json.dumps(meta,indent=2))
 except Exception as e:print(k,str(e),flush=True)
def run(qs):
 with c.ThreadPoolExecutor(10)as e:list(e.map(lambda t:fetch(*t),qs.items()))

