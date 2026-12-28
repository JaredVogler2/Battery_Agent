import urllib.request as ur
from pathlib import Path
import xml.etree.ElementTree as et
import concurrent.futures
base='https://dataserv.ub.tum.de/public.php/dav/files/m1762675/Corresponding%20Data%20for%20Rehm%20(2025)/'
def fetch(url,listing=False,limit=None):
 headers={'X-Requested-With':'XMLHttpRequest'}
 if listing:headers['Depth']='1'
 if limit:headers['Range']='bytes=0-'+str(limit-1)
 req=ur.Request(base+url, headers=headers,method='PROPFIND' if listing else 'GET')
 with ur.urlopen(req,timeout=90) as f:return f.read(limit)
def ls(d):
 xml=fetch(d,True)
 Path(d.strip('/').replace('/','-')+'.dav').write_bytes(xml)
 return [r.text.split('(2025)/')[-1] for r in et.fromstring(xml).iter('{DAV:}href')][1:]
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(4) as p:
  docs=p.submit(fetch,'README.txt')
  for names in p.map(ls,['OCV/','GEIS_RDC/']):print(names[:20])
  Path('README.txt').write_bytes(docs.result()); print(docs.result().decode('latin1')[:3000])
