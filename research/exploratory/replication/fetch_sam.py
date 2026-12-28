from ranges import *
import glob,sys
def process(e):
 try:return download(e)
 except Exception as ex:print('failed',e['name'],str(ex));return dict(**e,failure=str(ex))
def allfiles():
 dirs=sorted(glob.glob('[0-9]*.json'))
 entries=[r for f in dirs for r in json.load(open(f)) if '1C_dchg' in r['name']]
 with c.ThreadPoolExecutor(8) as p:
  out=list(p.map(process,entries))
 print(len(out),sum('failure'in e for e in out));Path('oneC.json').write_text(json.dumps(out,indent=2))
if __name__=='__main__':allfiles()
