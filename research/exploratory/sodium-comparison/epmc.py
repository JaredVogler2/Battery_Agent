import urllib.request as u, re,xml.etree.ElementTree as E,concurrent.futures as f
ids=['PMC10646896','PMC12855588','PMC13335756','PMC13352661','PMC13178537']
def get(i):
 try:
  d=u.urlopen('https://www.ebi.ac.uk/europepmc/webservices/rest/'+i+'/fullTextXML',timeout=16).read();open(i+'.xml','wb').write(d)
  t=E.fromstring(d)
  out=[]
  for x in t.iter():
   if x.tag in ('article-id','license','article-title','title','p','table-wrap') and x.find('ref') is None:
    out.append(re.sub(r'\s+',' ',''.join(x.itertext())))
  text='\n'.join(out)
  text=text.split('References\n')[0]
  open(i+'.txt','w').write(text)
  print(i,len(text),text[:240])
 except Exception as e:print(i,e)
with f.ThreadPoolExecutor(3) as pool:list(pool.map(get,ids))
