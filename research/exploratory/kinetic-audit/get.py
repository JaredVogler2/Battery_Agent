import urllib.request as u,concurrent.futures as c,sys
def get(x):
 p,url=x
 try:
  f=u.urlopen(url,timeout=35)
  print(p,f.status,f.headers.get('content-length'),f.geturl(),flush=True)
  data=f.read(50*10**6)
  open(p,'wb').write(data)
  print(p,len(data),data[:60],flush=True)
 except Exception as e:print(p,e,flush=True)
if __name__=='__main__':
 with c.ThreadPoolExecutor(12) as pool:list(pool.map(get,[tuple(x.split(' ',1)) for x in sys.stdin.read().splitlines()]))
