import os,json,urllib.request
def get(file,url):
 if not os.path.exists(file):
  d=urllib.request.urlopen(url, timeout=35).read()
  open(file,'wb').write(d)
 return json.load(open(file))
r=json.load(open('camAPI.json'))
b=get('cambundles.json',r['_links']['bundles']['href'])['_embedded']['bundles']
for a in b:
 print(a['name'])
 if a['name']=='ORIGINAL':
  files=get('camfiles.json',a['_links']['bitstreams']['href']+'?size=100')['_embedded']['bitstreams']
  for i,f in enumerate(files):
   print(i,f['name'],f['sizeBytes'],f['_links']['content']['href'])
