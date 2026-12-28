import urllib.request,urllib.parse,json,concurrent.futures as cf
qq=['"laser diffraction" "NMC"', '"laser diffraction" "battery"', '"particle-size distribution" "lithium"', '"particle size analysis" "batteries"', '"Mastersizer" "electrode"', '"particle size distribution" "graphite anode"', '"Anton Paar 1190"', '"NMC" "PSD"', '"NCM" "particle size distributions"', '"cathode" "particle size distribution"', '"particle size" "anode"', '"particle size distribution" "Li-ion"']
def query(it):
 i,q=it
 u='https://api.datacite.org/dois?'+urllib.parse.urlencode({'query':q,'resource-type-id':'dataset','page[size]':80})
 try:
  a=json.load(urllib.request.urlopen(u,timeout=32));open(f'dc{i}.json','w').write(json.dumps(a))
  print(i,len(a['data']),*[f"{b['id']} {b['attributes']['titles'][0]['title'][:98]}" for b in a['data'][:10]],sep='\n',flush=True)
 except Exception as e:print(i,e)
with cf.ThreadPoolExecutor(6) as t:list(t.map(query,enumerate(qq, start=30)))