import json,urllib.request as u,urllib.parse as up,concurrent.futures as cf
Q=['(JOURNAL:"Nat Commun" OR JOURNAL:"Commun Mater" OR JOURNAL:"Commun Chem" OR JOURNAL:"Sci Data") AND ("particle size distribution" OR "particle size analyzer" OR "laser diffraction") AND (NMC OR NCM OR "LiFePO4" OR "graphite anode" OR "graphite electrodes")','JOURNAL:"Nat Commun" AND ("laser diffraction" OR "laser scattering" OR "Mastersizer" OR "particle size analyzer") AND ("lithium" OR "electrode")','("particle size distribution" OR "laser diffraction") AND ("source data are provided" OR "source data are available") AND ("NMC" OR "NCM" OR "LiFePO4" OR "LFP" OR "graphite anode" OR "silicon anode")','("particle size distribution" AND ("NMC" OR "NCM" OR "battery")) AND (JOURNAL:"Sci Data" OR JOURNAL:"Data Brief")']
def pull(it):
 i,q=it
 try:
  a=json.load(u.urlopen("https://www.ebi.ac.uk/europepmc/webservices/rest/search?"+up.urlencode({'query':q+' AND OPEN_ACCESS:Y','format':'json','pageSize':250}),timeout=19))
  print(i,a['hitCount'],flush=True);json.dump(a['resultList']['result'],open(f'qp{i}.json','w'))
 except Exception as e:print(i,e)
with cf.ThreadPoolExecutor(4) as ex:list(ex.map(pull, enumerate(Q)))
