import urllib.request, json,concurrent.futures as cf
urls=['https://api.crossref.org/works?query.title=impact%20of%20particle%20size%20on%20kinetics%20and%20transport%20in&rows=2','https://api.datacite.org/dois?query=single%20particle%20NMC622%20kinetics&page[size]=25','https://api.datacite.org/dois?query=titles.title:%22single-particle%22%20AND%20battery&page[size]=60','https://api.datacite.org/dois?query=%22impact%20of%20particle%20size%20on%20kinetics%22','https://api.datacite.org/dois?query=%22equivalent%20diffusion%20length%22']
def fetch(i):
 try:
  p=urllib.request.urlopen(urls[i],timeout=18).read()
  open(f'search{i}.json','wb').write(p)
  if i==0:
   for x in json.loads(p)['message']['items']:print(x['DOI'],x['title'],x.get('link'),x.get('relation'))
  else:
   for x in json.loads(p)['data']:print(i,x['id'],x['attributes']['titles'][0]['title'])
 except Exception as e: print(i,e)
with cf.ThreadPoolExecutor(6) as e:list(e.map(fetch,range(len(urls))))
