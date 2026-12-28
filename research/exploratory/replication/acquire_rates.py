import glob,json,re,collections,zlib,struct,hashlib,sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor,as_completed
sys.path.insert(0,'/workspace/Battery_Agent/projects/ageing/scripts')
from duque_source import chunk,ARCHIVES
L=[r for f in sorted(glob.glob('[0-9]*.json'))for r in json.load(open(f)) if r['name'].endswith('.mat')and re.search(r'_(?:2|0\.5)C_dchg_',r['name'])]
assert len(L)==1424
def target(row):return Path(str(row['i']),row['name'])
def groups():
 out=[]
 for r in L:
  if target(r).is_file():continue
  assert target(r).resolve().is_relative_to(Path.cwd()) and r['method']in (0,8)
  if not out or r['i']!=out[-1][-1]['i'] or not 0<r['start']-out[-1][-1]['start']-out[-1][-1]['compressed']<=25000:out.append([])
  out[-1].append(r)
 return out
def getgroup(g):
 start=g[0]['start'];end=min(g[-1]['start']+g[-1]['compressed']+256,ARCHIVES[g[0]['i']][0])
 d=chunk(g[0]['i'],start,end-start)
 for r in g:
  i=r['start']-start;name,e=struct.unpack_from('<HH',d,i+26)
  assert d[i:i+4]==b'PK\x03\x04'and d[i+30:i+30+name].decode()==r['name']and struct.unpack_from('<H',d,i+8)[0]==r['method']
  j=i+30+name+e;b=d[j:j+r['compressed']]
  if r['method']==8:b=zlib.decompress(b,-15)
  assert len(b)==r['size'] and zlib.crc32(b)==r['crc']
  p=target(r);p.parent.mkdir(exist_ok=True,parents=True);p.write_bytes(b)
if __name__=='__main__':
 gs=groups();print('fetching',len(gs),'ranges',flush=True)
 with ThreadPoolExecutor(max_workers=5)as pool:
  fs=[pool.submit(getgroup,g) for g in gs]
  for j,f in enumerate(as_completed(fs)):
   try:f.result()
   except Exception as e:print('error',e)
   if j%100==0:print(j,flush=True)
 assert not groups()
 for r in L:
  b=target(r).read_bytes();assert len(b)==r['size'] and zlib.crc32(b)==r['crc'];r['sha256']=hashlib.sha256(b).hexdigest()
 Path('all_rates.json').write_text(json.dumps(L,indent=1))
 print('done',len(L),len(set(r['sha256']for r in L)))
