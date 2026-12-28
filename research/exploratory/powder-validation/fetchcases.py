import json,os,re,xml.etree.ElementTree as et,concurrent.futures as cf,urllib.request,zipfile,io
ids=json.load(open('selected.json'))
ids={k:a for k,a in ids.items() if 's41467' in a.get('doi','') and k not in ['PMC10449918','PMC7190643','PMC7210251','PMC5634447','PMC13389209','PMC11747337']}
def fetch(i):
 try:
  base=f"https://pmc-oa-opendata.s3.amazonaws.com/{i}.1/"
  name=i+".1.xml"
  if not os.path.exists(name):
   d=urllib.request.urlopen(base+name,timeout=8).read()
   open(name,'wb').write(d)
  r=et.parse(name)
  licenseText=' '.join(r.find('.//license').itertext())
  if 'creativecommons.org/licenses/by/4.0' not in et.tostring(r.find('.//license')).decode():print(i,licenseText[:140]);return
  files=list(dict.fromkeys(x.get('{http://www.w3.org/1999/xlink}href') for x in r.iter('media')))
  excel=[x for x in files if x and x.lower().endswith(('.xlsx','.xls','.zip'))]
  paras=[re.search('.{0,70}(particle size distribution|particle size analys|laser diffract|particle size analyz|Mastersizer).{0,95}',''.join(x.itertext()),re.I) for x in r.iter('p')]
  print(i,excel, [j.group() for j in paras if j][:3],flush=True)
  for f in excel[2:]:
   if not any(paras) or os.path.exists(f):continue
   a=urllib.request.urlopen(base+f,timeout=14)
   if int(a.headers.get('content-length','0'))>30e6:continue
   data=a.read(30000000)
   if data[:2]==b'PK' and len(data)<30000000:open(f,'wb').write(data)
 except Exception as e:print(i,e,flush=True)
with cf.ThreadPoolExecutor(6) as t:list(t.map(fetch,["PMC11897329"]))
