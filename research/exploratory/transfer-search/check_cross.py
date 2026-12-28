from intermittent import read_blocks, observe, RATES
from pathlib import Path
from rate_change import reference,factors
import traceback
def audit(path):
 data=path.open(encoding='latin1').read(2200).splitlines()
 cell=next(x.split(':')[1].strip() for x in data if 'Battery serial:' in x)
 chamber=int(path.name.split('_')[-1][:2])
 try:
  ref=reference(path,cell,chamber)
  curve,blocks,s=read_blocks(path,cell)
  norm=blocks[0]
  info=dict(prior_end_h=norm['t'],record=path.name,slow_Wh=norm['wh'],slow_Ah=norm['ah'],integral_Wh=norm['iwh'],integral_Ah=norm['iah'])
  scale=factors(ref,info)
  pulses=[list(observe(blocks,cell,chamber,r)) for r in RATES]
  print(cell,path.name,len(curve),[len(r) for r in pulses],max(x['error_pct'] for row in pulses for x in row),flush=True)
 except Exception as er:
  print('problem',cell,path.name,repr(er),flush=True)
if __name__=='__main__':
 import time
 seen=set()
 for i in range(225):
  for f in sorted(Path('OCV').glob('*/*MRe*.txt')):
   if f not in seen:
    audit(f)
    seen.add(f)
  if len(seen)==48:break
  time.sleep(2)
