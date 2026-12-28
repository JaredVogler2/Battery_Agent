import urllib.request,urllib.parse,json,concurrent.futures as cf
urls={'fig1': 'https://api.figshare.com/v2/articles/12158790', 'fig2': 'https://api.figshare.com/v2/articles?resource_doi=10.1149%2F1945-7111%2Fabc4c1', 'fig3': 'https://api.figshare.com/v2/articles/33046988', 'men1': 'https://data.mendeley.com/datasets/vh5grc6y7f/1', 'zen4': 'https://zenodo.org/records/17348838', 'fig4': 'https://api.figshare.com/v2/articles?resource_doi=10.1021/acsnano.5c17777', 'fig5': 'https://api.figshare.com/v2/articles?resource_doi=10.1149/1945-7111/ab9050', 'fig6': 'https://api.figshare.com/v2/articles?resource_doi=10.1002/aenm.201200932'}
def query(it):
 i,u=it
 try:
  a=urllib.request.urlopen(u,timeout=25);b=a.read(1500000);open(f'{i}.json','wb').write(b)
  print(i,len(b),b[:160],flush=True)
 except Exception as e:print(i,e,flush=True)
with cf.ThreadPoolExecutor(6) as t:list(t.map(query,urls.items()))