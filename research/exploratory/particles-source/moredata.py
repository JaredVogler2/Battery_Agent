import urllib.request,urllib.parse,json,concurrent.futures as cf
qq=['"NMC" "particle size"', '"electrode" "particle size distribution"', '"NMC" "microstructure"', '"battery" "particle size distribution"', '"anode" "particle sizes"', '"microstructure" "battery" "tortuosity"', '"NMC" "tomographic data"', '"NMC" "nano-CT"', '"graphite" "anode" "tomography"', '"NMC" "single particle"', '"CAM" "powder" "cathode"', '"lithium" "electrode" "particle size"']
def query(it):
 i,q=it
 u='https://api.datacite.org/dois?'+urllib.parse.urlencode({'query':q,'resource-type-id':'dataset','page[size]':80})
 try:
  a=json.load(urllib.request.urlopen(u,timeout=42));open(f'dc{i}.json','w').write(json.dumps(a))
  print(i,len(a['data']),*[f"{b['id']} {b['attributes']['titles'][0]['title'][:98]}" for b in a['data'][:10]],sep='\n',flush=True)
 except Exception as e:print(i,e)
with cf.ThreadPoolExecutor(6) as t:list(t.map(query,enumerate(qq, start=10)))