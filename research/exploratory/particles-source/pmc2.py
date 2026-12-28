import urllib.request,urllib.parse,json,concurrent.futures as cf,xml.etree.ElementTree as et,re
questions=['JOURNAL:"Nat Commun" AND ("particle size distribution" OR "size distribution" OR "particle sizes") AND (NMC OR NCM OR "lithium cathode" OR "graphite" OR "LiFePO4") AND (cathode OR anode)', '("particle size distribution" OR "particle diameter") AND ("Source Data" OR "source data are provided") AND ("cathodes" OR "electrodes") AND ("Li-ion" OR "lithium-ion") AND ("tomography" OR "particles")', '("particle sizes" OR "particle radius" OR "particle diameter") AND ("source data" OR "supplementary data") AND (cathode OR anode) AND (NMC811 OR LiFePO4 OR NMC OR NCM OR "graphite anode") AND ("grain" OR "tomography")']
def query(it):
 i,q=it
 u='https://www.ebi.ac.uk/europepmc/webservices/rest/search?'+urllib.parse.urlencode({'query':q+' AND OPEN_ACCESS:Y AND LICENSE:"CC BY"','pageSize':200,'format':'json'})
 try:
  a=json.load(urllib.request.urlopen(u,timeout=20));open(f'ep{i}.json','w').write(json.dumps(a))
  print(i,a['hitCount'],*[f"{b.get('pmcid')} {b.get('title','')[:105]}" for b in a['resultList']['result'][:7]],sep='\n',flush=True)
 except Exception as e:print(i,e)
with cf.ThreadPoolExecutor(5) as t:list(t.map(query,enumerate(questions,4)))