import cycling_energy, checkups, rollback
import time, json
from pathlib import Path
folder=Path('/workspace/scratch/ageing-transfer')
out=folder.parent/'availability'
out.mkdir(exist_ok=True)
manifest=checkups.manifest(folder)
for i,r in enumerate(checkups.sample(0,None)):
    file=checkups.file_for(r,folder)
    store=out/(file.stem+'.json')
    if store.exists(): continue
    while not file.exists(): time.sleep(2)
    try:
        row=cycling_energy.record(file,manifest[r['path'][:-3]+'txt'],r['cell'],r['protocol'],'cycling',integrated=True)
        steps=list(rollback.audit(file,row))
        store.write_text(json.dumps([row,steps]))
    except Exception as ex: print(i,file,ex,flush=True)
    if i%50==0:print('processed',i,flush=True)
