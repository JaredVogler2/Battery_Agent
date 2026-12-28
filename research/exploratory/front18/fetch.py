import urllib.parse,urllib.request,json,concurrent.futures as f
def get(q):
 r=urllib.request.urlopen('https://www.ebi.ac.uk/europepmc/webservices/rest/search?'+urllib.parse.urlencode(dict(query='DOI:'+q,format='json')),timeout=25)
 print(r.status,r.read()[:680])
with f.ThreadPoolExecutor(4) as pool:list(pool.map(get,['10.1002/advs.202400953','10.1021/acsomega.5c04052']))
