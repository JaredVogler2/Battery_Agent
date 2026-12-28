import urllib.request,xml.etree.ElementTree as et,concurrent.futures as cf,zipfile,io,re
def look(i):
 r=et.parse(f'PMC{i}.1.xml');base=f'https://pmc-oa-opendata.s3.amazonaws.com/PMC{i}.1/'
 names=list(dict.fromkeys(x.get('{http://www.w3.org/1999/xlink}href') for x in r.iter('media')))
 for f in names:
  if not f or not f.endswith('.xlsx'):continue
  try:
   u=urllib.request.urlopen(base+f,timeout=15)
   if int(u.headers.get('Content-length','0'))>45e6:print(i,f,'large');continue
   z=zipfile.ZipFile(io.BytesIO(u.read(45000000)))
   sheets=[x.attrib.get('name') for x in et.fromstring(z.read('xl/workbook.xml')).iter() if x.tag.endswith('}sheet')]
   words=[''.join(x.itertext()) for x in et.fromstring(z.read('xl/sharedStrings.xml'))] if 'xl/sharedStrings.xml' in z.namelist() else []
   print(i,f,len(sheets),sheets[-3:], [w for w in words if re.search('size|diameter|volume|frequency|PSD|particle|diff.\s*vol|µm|μm',w,re.I)][:13],flush=True)
   for j,sheet in enumerate(sheets):
    if not re.search('S7|S11|S12|S13|S8|S9|PSD|Size',sheet,re.I):continue
    with z.open(f'xl/worksheets/sheet{j+1}.xml') as x:
     he=x.read(3300).decode('utf8','ignore')
    hdr=[words[int(a)] for a in re.findall('t="s"><v>([0-9]+)</v>',he)]
    if hdr: print(i,sheet,hdr[:6],flush=True)
  except Exception as e:print(i,e)
with cf.ThreadPoolExecutor(5) as p: list(p.map(look,[12559224,12635391,11830797,12847956,13547342,12475438]))
