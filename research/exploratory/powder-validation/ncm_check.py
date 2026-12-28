import urllib.request as u,io,fitz,openpyxl,concurrent.futures as cf,xml.etree.ElementTree as et,hashlib
base='https://pmc-oa-opendata.s3.amazonaws.com/PMC12559224.1/41467_2025_64532_MOESM'
def read(end):
 b=u.urlopen(base+end,timeout=18).read();print(end,len(b),hashlib.sha256(b).hexdigest(),flush=True)
 if end.endswith('xlsx'):
  a=openpyxl.load_workbook(io.BytesIO(b),read_only=True,data_only=True)['Fig. S7']
  r=list(a.values); print(a.max_row,a.max_column,r[:5],r[-2:],flush=True)
  for c in zip(*r[3:]):
   v=[x for x in c if isinstance(x,(int,float))]
   if v:print('n,sum,range',len(v),sum(v),min(v),max(v),flush=True)
 else:
  d=fitz.open(stream=b,filetype='pdf')
  for i,p in enumerate(d):
   t=p.get_text()
   if 'Fig. S7' in t or 'Figure S7' in t or 'particle size' in t.lower():
    print(i,t[:380],flush=True)
    from PIL import Image
    import subprocess
    b1=p.get_pixmap(matrix=fitz.Matrix(2,2)).tobytes('png')
    for psm in ['11','12']:
     q=subprocess.run(['tesseract','stdin','stdout','--psm',psm],input=b1,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL)
     print(i, q.stdout.decode()[:430],flush=True)
r=et.parse('PMC12559224.1.xml');print(r.findtext('.//article-title'),[x.get('{http://www.w3.org/1999/xlink}href') for x in r.iter('media')][:4])
with cf.ThreadPoolExecutor(2) as pool:list(pool.map(read,['3_ESM.xlsx','1_ESM.pdf']))
