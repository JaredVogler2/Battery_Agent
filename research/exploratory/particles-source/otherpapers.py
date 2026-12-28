import os,urllib.request,xml.etree.ElementTree as et,concurrent.futures as cf
ids='12913984 12443997 10876981 8316340 8520018 8551326 5834541 13270636 5719043 6249257 11935889 8624508 13528682 10821151 11997945'.split()
def get(i):
 try:
  path=i+'.xml'
  if not os.path.exists(path) or os.path.getsize(path)<500:
   url=f'https://pmc-oa-opendata.s3.amazonaws.com/PMC{i}.1/PMC{i}.1.xml'
   d=urllib.request.urlopen(url,timeout=12).read()
   open(path,'wb').write(d)
  r=et.parse(path)
  tags=[(''.join(x.itertext())[:90]) for x in r.iter('fig') if 'size' in ''.join(x.itertext()).lower()]
  links=list(set(x.get('{http://www.w3.org/1999/xlink}href','') for x in r.iter('media')))
  print(i,tags,[x for x in links if x.endswith(('xlsx','csv','zip','xls'))],flush=True)
 except Exception as e: print(i,e,flush=True)
with cf.ThreadPoolExecutor(4) as t:list(t.map(get, ids))
