"""Independent A29 to A32 scoring from the pinned extracts. Run python3 independent.py REPO."""
from collections import defaultdict
import csv
from decimal import Decimal as D
from itertools import combinations
from pathlib import Path
from statistics import mean
import sys

base=Path(sys.argv[1])/'projects/ageing/results'


def read(name):
    with (base/f'{name}.csv').open() as f:
        return list(csv.DictReader(f))


def forecast(r,d,key):
    x = D(r[key])
    distance = [abs(D(a[key])-x) for a in d]
    m = min(distance)
    return mean(D(a['actual']) for a,b in zip(d,distance) if b==m)


def equal(a,b):
    if abs(D(str(a))-D(str(b)))>D('1e-9'):
        raise AssertionError((a,b))


def check(rows,donors,output):
    losses = [[],[]]
    for r in rows:
        for k,(field,label) in enumerate(zip(('V_10','V_end'),('early','last'))):
            p=mean(forecast(r,d,field) for d in donors)
            same=output[r['pulse']]
            equal(p,same[label])
            equal(r['actual'],same['actual'] if 'actual' in same else same['truth'])
            losses[k].append(abs(p-D(r['actual'])))
    return list(map(mean,losses))


files=defaultdict(list)
targets={(r['model'],r['chamber'],r['cell'],r['pulse']):r['actual']
         for r in read('chemistry_inputs') if r['rate']=='1C'}
for r in read('pause_voltages'):
    if r['model']=='HAIDI':
        key=(r['model'],r['chamber'],r['cell'])
        files[key].append(dict(r,actual=targets[key+(r['pulse'],)]))
outputs=defaultdict(dict)
for r in read('rest_transfer_predictions'):
    if r['model']=='HAIDI' and r['sample']=='all':
        outputs[r['model'],r['chamber'],r['cell']][r['pulse']]=r
bounds={(r['chamber'],r['cell'],r['reading']):r for r in read('rest_timing_cases')
        if r['model']=='HAIDI' and r['mV']=='1' and r['common_mV']=='0'}
scores=[]
for k,seq in files.items():
    for t in ('10','end'):
        # Direct closed-interval enumeration using lower and upper measurement limits.
        bands=[(D(r['V_'+t])-D('.001'),D(r['V_'+t])+D('.001'),D(r['actual'])) for r in seq]
        gap=max((abs(c-f) for (a,b,c),(d,e,f) in combinations(bands,2)
                 if max(a,d)<=min(b,e)),default=D(0))
        equal(gap/2,bounds[k[1],k[2],t]['bound_Wh'])
    refs=[v for q,v in files.items() if q[1]==k[1] and q!=k]
    if len(refs)!=3:
        raise ValueError(k)
    scores.append(check(seq,refs,outputs[k]))
print('HAIDI paired forecasts',sum(map(len,files.values())), 'early and final MAE',*[float(mean(z)) for z in zip(*scores)])
checks={r['record']:r for r in read('a123_audit') if not r['duplicate_of'] and
        int(r['rests'])>=3 and r['complete']=='True' and not r['messages'] and
        not sum(int(r[k]) for k in ('flagged_rows','negative_step','backwards'))}
initial=[k for k,r in checks.items() if r['cycle']=='0']
tests=defaultdict(list)
for r in read('a123_inputs'):
    if r['record'] in checks:
        tests[r['record']].append(r)
outputs=defaultdict(dict)
for r in read('a123_predictions'):
    if r['outcome']=='actual' and r['scenario'] in ('initial','latest'):
        outputs[r['record']][r['pulse']]=r
if set(tests)!=set(outputs):
    raise AssertionError('visit selection')
for group in (initial,set(tests)-set(initial)):
    balanced=defaultdict(list)
    for k in group:
        cell=checks[k]['cell']
        if k in initial:
            refs=[t for t in initial if t!=k]
        else:
            past={r['end']:name for name,r in checks.items() if r['cell']==cell and r['end']<checks[k]['start']}
            refs=[past[max(past)]]
        if set(refs)!=set(outputs[k]['1']['prior'].split('|')):
            raise ValueError('date match')
        balanced[cell].append(check(tests[k],[tests[h] for h in refs],outputs[k]))
    print('A123 paired forecasts',sum(len(tests[k]) for k in group),'early and final MAE',
          *[float(mean(mean(pair[j] for pair in series) for series in balanced.values())) for j in (0,1)])
