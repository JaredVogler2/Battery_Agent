import urllib.request as u, zipfile,io,struct,zlib,hashlib,concurrent.futures as c
def get(i):
 def r(a,b):
  raw=u.urlopen(u.Request('https://borealisdata.ca/api/access/datafile/'+str(i),headers={'Range':f'bytes={a}-{b}'}),timeout=15)
  assert raw.status==206,raw.status
  return raw.read(3000000)
 count={652693:855456121,652694:1235991595,652727:1280745394}[i]
 d=r(count-300000,count-1)
 z=zipfile.ZipFile(io.BytesIO(d)); L=[x for x in z.infolist() if 'HPPC' in x.filename]
 print(i,[(k.filename,k.compress_size) for k in L[:4]])
 for k in [x for x in L if '/Cycle 0/' in x.filename and x.filename.lower().endswith(('.csv','.mat'))]:
  a=k.header_offset+count-len(d);b=a+256+k.compress_size
  t=r(a,b);assert t.startswith(b'PK')
  off=30+sum(struct.unpack('<HH',t[26:30]));x=zlib.decompress(t[off:off+k.compress_size],-15);assert zlib.crc32(x)==k.CRC; print(k.filename,a,b,len(x),hashlib.sha256(x).hexdigest());open(str(i)+'-'+k.filename.split('/')[-1],'wb').write(x)
with c.ThreadPoolExecutor(3) as e:list(e.map(get,[652693,652694,652727]))
