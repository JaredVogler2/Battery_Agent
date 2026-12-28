from urllib.request import urlopen
from concurrent.futures import ThreadPoolExecutor as Pool
from pathlib import Path
from hashlib import sha256
def get(name):
 code='PMC11337062' if name.startswith('ADVS') else 'PMC12332679'
 try:
  r=urlopen(f'https://pmc-oa-opendata.s3.amazonaws.com/{code}.1/{name}',timeout=30).read()
  Path(name).write_bytes(r)
  print(name,len(r),sha256(r).hexdigest())
 except Exception as e:print(name,e)
with Pool(5) as pool:list(pool.map(get,['ADVS-11-2400953-'+k for k in ['g002.jpg','g008.jpg','s001.docx']]+['ao5c04052_'+k for k in ['si_001.pdf','0006.jpg','0007.jpg']]))
