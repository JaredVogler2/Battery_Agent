import urllib.request,urllib.parse,json,concurrent.futures as cf
fig=json.load(open('../particles-source/fig3.json'))
print(fig['doi'],fig['files'],fig['license'])
def run(item):
 i,url=item
 try:
  a=urllib.request.urlopen(urllib.request.Request(url,headers={'Range':'bytes=274758386-274823921'} if i==0 else {}),timeout=20)
  b=a.read(2500000);print(i,a.getcode(),a.headers.get('Content-Type'),len(b), b[:120])
  open(f'lfp{i}.dat','wb').write(b)
 except Exception as e:print(i,e)
urls=[fig['files'][0]['download_url'],'https://api.figshare.com/v2/articles/33046988/versions/1','https://api.figshare.com/v2/articles/33046988/versions/2','https://api.figshare.com/v2/articles/33046988/versions/3','https://doi.org/10.57760/sciencedb.j00125.000a1','https://doi.org/10.57760/sciencedb.partic.00092','https://zenodo.org/records/14045490','https://api.repository.cam.ac.uk/server/api/core/bitstreams/1e938c58-66ac-4daf-9d64-578b2d0a3a4f/content']
with cf.ThreadPoolExecutor(8) as t:list(t.map(run,enumerate(urls)))
