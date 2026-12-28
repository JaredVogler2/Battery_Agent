from cache import *
import io,zipfile,zlib,struct,time
j=json.load(open('sam'))['data']['latestVersion']
s={a['dataFile']['id']:a['dataFile'] for a in j['files']}
root='https://borealisdata.ca/api/access/datafile/'
def rng(i,a,b):
 for trial in range(3):
  try:
   x=u.urlopen(u.Request(root+str(i),headers={'Range':f'bytes={a}-{b}'}),timeout=18)
   assert x.status==206 and x.headers['Content-Range']==f'bytes {a}-{b}/{s[i]["filesize"]}',(x.status,x.headers)
   d=x.read(b-a+2);assert len(d)==b-a+1
   return d
  except Exception as e:
   if trial==2:raise
   time.sleep(1)
class Tail(io.BytesIO):
 def __init__(self,tail,total):
  super().__init__(tail);self.origin=total-len(tail)
 def tell(self):return super().tell()+self.origin
 def seek(self,n,whence=0):return super().seek(n if whence else n-self.origin,whence)+self.origin
def listing(i):
 size=s[i]['filesize'];f=Path(str(i)+'.dir')
 if not f.is_file():f.write_bytes(rng(i,size-600000,size-1))
 with zipfile.ZipFile(Tail(f.read_bytes(),size)) as z:
  for v in z.infolist():
   a=v.header_offset
   yield dict(i=i,name=v.filename,start=a,compressed=v.compress_size,size=v.file_size,crc=v.CRC,method=v.compress_type)
def download(e):
 i=e['i'];a=e['start'];b=min(a+e['compressed']+256,s[i]['filesize']-1)
 f=Path(str(i),e['name']);assert f.resolve().is_relative_to(Path(str(i)).resolve())
 if f.exists():d=f.read_bytes()
 else:
  raw=rng(i,a,b)
  assert raw.startswith(b'PK\x03\x04')
  namelen,extra=struct.unpack('<HH',raw[26:30]);assert raw[30:30+namelen].decode()==e['name']
  p=30+namelen+extra;d=raw[p:p+e['compressed']]
  if e['method']==8:d=zlib.decompress(d,-15)
 assert len(d)==e['size'] and zlib.crc32(d)==e['crc']
 f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(d)
 return dict(**e,sha256=hashlib.sha256(d).hexdigest())
def inventory(i):
 try:
  L=list(listing(i));print(i,len(L),L[1]['name'],flush=True);Path(f'{i}.json').write_text(json.dumps(L,indent=1))
 except Exception as e:print('FAIL',i,str(e))
if __name__=='__main__':
 with c.ThreadPoolExecutor(6) as e:list(e.map(inventory,list(s)[3:]))
