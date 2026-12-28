import urllib.request as u,urllib.parse as p,json,concurrent.futures as f
def get(terms):
 query='(TITLE_ABS:"'+terms+'") AND (TITLE_ABS:"sodium" OR TITLE_ABS:"Na-ion") AND OPEN_ACCESS:Y'
 url='https://www.ebi.ac.uk/europepmc/webservices/rest/search?'+p.urlencode(dict(query=query,format='json',pageSize=100,resultType='core'))
 try:
  a=json.load(u.urlopen(url,timeout=24));open(terms.replace(' ','_')+'.json','w').write(json.dumps(a))
  print(terms,a['hitCount'])
 except Exception as e: print(terms,e)
if __name__=='__main__':
 with f.ThreadPoolExecutor(3)as pool: list(pool.map(get,['presodiation','pre-sodiation','sodium compensation','sacrificial sodium','sodium replenishment','sodium supplement']))
