import urllib.request,urllib.parse,json,concurrent.futures as cf
qq=['"NMC" "particle size"','"graphite" "particle size distribution" "battery"','"particle size" "cathodes"','"NMC" "Tomography" "Ebner"','"NMC" "particles" "segmentation"','"battery" "particle size distributions"','"LiFePO4" "particle size"','"Hwee Jien Tan"','"Study of Particle Size Distribution Effects"','"NMC" "particle network"']
def query(it):
 i,q=it
 u='https://api.datacite.org/dois?'+urllib.parse.urlencode({'query':q,'resource-type-id':'dataset','page[size]':80})
 try:
  a=json.load(urllib.request.urlopen(u,timeout=15));open(f'dc{i}.json','w').write(json.dumps(a))
  print(i,len(a['data']),*[f"{b['id']} {b['attributes']['titles'][0]['title'][:98]}" for b in a['data'][:10]],sep='\n',flush=True)
 except Exception as e:print(i,e)
with cf.ThreadPoolExecutor(6) as t:list(t.map(query,enumerate(qq)))
