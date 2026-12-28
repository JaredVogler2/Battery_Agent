import urllib.request as u, zipfile,io,json
from pathlib import Path
dct={}
for i,count in {652693:855456121,652694:1235991595,652727:1280745394}.items():
 p=Path(str(i)+'.dirpart')
 if not p.exists():
  req=u.Request('https://borealisdata.ca/api/access/datafile/'+str(i),headers={'Range':f'bytes={count-300000}-{count-1}'})
  with u.urlopen(req,timeout=30) as raw:
   assert raw.status==206
   p.write_bytes(raw.read())
 z=zipfile.ZipFile(io.BytesIO(p.read_bytes()))
 items=[[x.filename, x.header_offset+count-300000,x.compress_size,x.file_size,x.CRC] for x in z.infolist() if 'HPPC' in x.filename and x.filename.lower().endswith('.csv')]
 print(i,len(items),sum(x[2]for x in items),items[0],items[-1])
 print([item[0].split('/')[-2] for item in items][:65])
 dct[i]=items
Path('inventory.json').write_text(json.dumps(dct))
