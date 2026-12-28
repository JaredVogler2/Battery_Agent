import urllib.request,urllib.parse,json,concurrent.futures as cf
urls={'cam':'https://api.datacite.org/dois/10.17863/cam.117513','fig':'https://api.figshare.com/v2/articles?resource_doi=10.1149/1945-7111/ae0f56','zen1':'https://zenodo.org/api/records/6410796','zen2':'https://zenodo.org/api/records/5888945','ebner':'https://api.crossref.org/works/10.1002/aenm.201200932','ebner2':'https://data.mendeley.com/public-api/datasets?query=NMC'}
def query(it):
 i,u=it
 try:
  a=urllib.request.urlopen(u,timeout=25);b=a.read(1500000);open(f'{i}.json','wb').write(b)
  print(i,len(b),b[:160],flush=True)
 except Exception as e:print(i,e,flush=True)
with cf.ThreadPoolExecutor(6) as t:list(t.map(query,urls.items()))
