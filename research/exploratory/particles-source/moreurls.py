import urllib.request,urllib.parse,json,concurrent.futures as cf
urls={'camhdl': 'https://hdl.handle.net/api/handles/1810/388687', 'camAPI': 'https://api.repository.cam.ac.uk/server/api/pid/find?id=1810%2F388687', 'camAPI2': 'https://www.repository.cam.ac.uk/server/api/pid/find?id=1810%2F388687', 'camAPI3': 'https://api.repository.cam.ac.uk/server/api/core/items', 'camOP': 'https://api.openalex.org/works/https://doi.org/10.1021/acsnano.5c17777', 'camCR': 'https://api.crossref.org/works/10.1021/acsnano.5c17777', 'eth': 'https://www.nrel.gov/transportation/microstructure.html', 'EB': 'https://www.batteryarchive.org/microstructure.html'}
def query(it):
 i,u=it
 try:
  a=urllib.request.urlopen(u,timeout=25);b=a.read(1500000);open(f'{i}.json','wb').write(b)
  print(i,len(b),b[:160],flush=True)
 except Exception as e:print(i,e,flush=True)
with cf.ThreadPoolExecutor(6) as t:list(t.map(query,urls.items()))