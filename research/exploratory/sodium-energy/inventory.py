import urllib.request as u,urllib.parse as p,json,concurrent.futures as f,xml.etree.ElementTree as E
def get(id):
 url='https://pmc-oa-opendata.s3.amazonaws.com/?'+p.urlencode(dict(prefix='PMC'+id+'.'))
 try:
  a=u.urlopen(url,timeout=15).read(); open(id+'.xml','wb').write(a);tree=E.fromstring(a);print(id,[(x.findtext('{*}Key'),x.findtext('{*}Size')) for x in tree.findall('{*}Contents') if not x.findtext('{*}Key').endswith(('.jpg','.png','.gif','.jpeg'))])
 except Exception as e: print(id,e)
if __name__=='__main__':
 with f.ThreadPoolExecutor(4)as pool: list(pool.map(get,['12748663','13352661','12855588','10646896','13335756','13796807']))
