import urllib.request,urllib.parse,json,concurrent.futures as cf,xml.etree.ElementTree as et,re
questions=['(NMC OR NCM) AND "particle size distribution" AND (D10 OR D90 OR "laser diffraction")','"graphite" AND "particle size distribution" AND "electrode" AND (D10 OR D90 OR "laser diffraction")','"particle size distribution" AND ("LiFePO4" OR LiNi) AND ("particle diameter" OR frequency OR "particle radius")', '"particle size" AND "tomography" AND ("NMC" OR "NMC811") AND "segmentation"']
def query(it):
 i,q=it
 u='https://www.ebi.ac.uk/europepmc/webservices/rest/search?'+urllib.parse.urlencode({'query':q+' AND OPEN_ACCESS:Y AND LICENSE:"CC BY"','pageSize':80,'format':'json'})
 try:
  a=json.load(urllib.request.urlopen(u,timeout=20));open(f'ep{i}.json','w').write(json.dumps(a))
  print(i,a['hitCount'],*[f"{b.get('pmcid')} {b.get('title','')[:105]}" for b in a['resultList']['result'][:7]],sep='\n',flush=True)
 except Exception as e:print(i,e)
with cf.ThreadPoolExecutor(5) as t:list(t.map(query,enumerate(questions)))
