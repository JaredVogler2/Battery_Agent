import urllib.request as u, re, xml.etree.ElementTree as ET, concurrent.futures as f,hashlib
def get(c):
 url=f'https://www.ebi.ac.uk/europepmc/webservices/rest/{c}/fullTextXML'
 data=u.urlopen(url,timeout=22).read()
 root=ET.fromstring(data)
 print(c,hashlib.sha256(data).hexdigest())
 open(c+'.xml','wb').write(data)
 with open(c+'.txt','w') as s:
  for tag in ['permissions','body//p']:
   for p in root.findall('.//'+tag):print(' '.join(''.join(p.itertext()).split()),file=s)
with f.ThreadPoolExecutor(4) as pool:list(pool.map(get,['PMC11337062','PMC12332679']))
