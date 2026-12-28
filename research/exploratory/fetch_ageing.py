import calendar_files as cal,checkups,audit
from pathlib import Path
import hashlib,time,concurrent.futures,collections
root=Path('/workspace/scratch/ageing-transfer')
lookup=checkups.manifest(root)
tasks=[]
for r in checkups.sample():
 src=r['path'][:-3]+'txt'
 tasks.append((src,checkups.file_for(r,root)))
for src,d in cal.intermediate(root,('01','09'))+cal.intermediate(root,[f'{i:02d}' for i in range(2,9)]):
 tasks.append((src,root/Path(src).parent.name/Path(src).name))
def get(entry):
 src,dst=entry
 dst.parent.mkdir(parents=True,exist_ok=True)
 digest=lookup[src]
 for i in range(3):
  try:
   data=dst.read_bytes() if dst.exists() else audit.download(src)
   if hashlib.sha3_512(data).hexdigest()!=digest: raise ValueError('bad checksum')
   if not dst.exists():dst.write_bytes(data)
   return True
  except Exception as exc:
   print(i,src,exc,flush=True)
   if i<2:time.sleep(2**i)
 return False
print('Start',len(tasks),flush=True)
for i in range(0,len(tasks),40):
 with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
  outcome=list(pool.map(get,tasks[i:i+40]))
 print(i,sum(outcome),'of',len(outcome),flush=True)
