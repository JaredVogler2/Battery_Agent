import glob,zipfile,xml.etree.ElementTree as e,itertools,collections
x=zipfile.ZipFile(glob.glob('*.xlsx')[0]); sheets=e.fromstring(x.read('xl/workbook.xml')).find('{*}sheets')
strings=[''.join(s.itertext()) for s in e.fromstring(x.read('xl/sharedStrings.xml'))]
def read(i):
 with x.open('xl/worksheets/sheet%d.xml'%i) as f:
  for _,row in e.iterparse(f):
   if not row.tag.endswith('}row'):continue
   out={}
   for c in row:
    k=c.get('r').rstrip('0123456789'); val=c.findtext('{*}v')
    if val: out[k]=strings[int(val)] if c.get('t')=='s' else val
   yield row.get('r'),out
   row.clear()
if __name__=='__main__':
 for i in (16,20,21,22,42):
  print(i,sheets[i-1].get('name'))
  for k,r in itertools.islice(read(i),6):print(k,list(r.items())[:20])
