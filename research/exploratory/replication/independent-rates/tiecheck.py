from local import *
from decimal import Decimal
import csv
s=[r for r in csv.DictReader(open('/workspace/Battery_Agent/projects/ageing/results/shared_jumps.csv')) if r['cohort']=='primary' and r['cycle'] in ['1579','560','1658']]
for r in s:
 if not ((r['cell']=='BCNP1s' and r['role']=='two') or (r['cell']=='NEGPulse' and r['role']=='one')):continue
 rec=next(x.record for v in visits(temp=True)[r['cell']] for x in v if x.arm==r['role'].replace('one','1C').replace('two','2C') and x.cycle==int(r['source_cycle']))
 d=loadmat(files[rec],simplify_cells=True)['meas']; t=d['Time']
 T=[Decimal(str(v))for v in d['Battery_temp_DegC']];D=[b-a for a,b in zip(T,T[1:])]
 peak=max(map(abs,D));ties=[i+1 for i,v in enumerate(D) if abs(v)==peak]
 print(r['cell'],r['cycle'],peak,ties)
 assert ties[0]==int(r['peak_end_index'])
 assert float(D[ties[0]-1])==float(r['peak_delta_C'])
