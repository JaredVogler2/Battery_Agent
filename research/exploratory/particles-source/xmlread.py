import urllib.request,urllib.parse,json,concurrent.futures as cf,xml.etree.ElementTree as et,re,os
ids='7210251 7190643 7312274 13270636 10449918 10821151 8624508 8308424 11935889 13658891 13528682 12003504 8708259 11997945 9078586'.split()
def query(i):
 u='https://www.ebi.ac.uk/europepmc/webservices/rest/PMC'+i+'/fullTextXML'
 try:
  if not os.path.exists(i+'.xml'):open(i+'.xml','wb').write(urllib.request.urlopen(u,timeout=20).read())
  r=et.parse(i+'.xml')
  data='\n'.join(''.join(x.itertext()) for x in r.iter('p'))
  open(i+'.txt','w').write(data)
  t=[x for x in data.splitlines() if re.search('available .*request|supplementary data|source data|zenodo|figshare|github|data available|doi.org/10|dryad',x,re.I)]
  tn=[''.join(x.itertext())[:175] for x in r.iter('table-wrap') if re.search('D10|D50|D90|particle size', ''.join(x.itertext()),re.I)]
  files=[(x.tag,x.attrib.get('{http://www.w3.org/1999/xlink}href','')) for x in r.iter() if x.tag in ['media','supplementary-material']]
  print(i,tn,files[:5],[j[:180] for j in t[-2:]],sep=' ',flush=True)
 except Exception as e:print(i,e,flush=True)
with cf.ThreadPoolExecutor(4) as t:list(t.map(query,ids))
