import urllib.request,concurrent.futures as cf
file='41467_2023_40574_MOESM5_ESM.xlsx'
urls=['https://static-content.springer-cdn.net/esm/art%3A10.1038%2Fs41467-023-40574-6/MediaObjects/'+file,'https://pmc-oa-opendata.s3.amazonaws.com/PMC10449918.1/'+file, 'https://pmc.ncbi.nlm.nih.gov/articles/instance/10449918/bin/'+file, 'https://pmc-oa-opendata.s3.amazonaws.com/?list-type=2&prefix=PMC10449918']
def run(it):
 i,url=it
 try:
  r=urllib.request.urlopen(url, timeout=28);d=r.read(40000000);open(f'graphite{i}.dat','wb').write(d);print(i,len(d),d[:95],flush=True)
 except Exception as e:print(i,e,flush=True)
with cf.ThreadPoolExecutor(4) as t:list(t.map(run,enumerate(urls)))
