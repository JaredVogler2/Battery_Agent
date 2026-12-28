"""Verify the per-dip sensitivity with rational arithmetic on extracted decimal values."""
import csv
from fractions import Fraction as Q
from collections import defaultdict
from statistics import median
from pathlib import Path
import sys

base, archive = map(Path, sys.argv[1:])
sys.path.insert(0,str(base/'projects/charging/scripts'))
from impedance_pulses import inputs

def convert(value):
    return Q(str(value))

rows = inputs(archive)[0]
pairs = defaultdict(dict)
for row in rows:
    if row['ms']!=100 or row['kind'] not in ('small','large') or row['T']<=0:
        continue
    k = tuple(row[x] for x in ('model','T','cell','soc'))
    assert row['kind'] not in pairs[k]
    pairs[k][row['kind']] = row

groups = defaultdict(list)
sodium = {}
allowances = ['0','0.5','1','2','3','5']
for (model,t,cell,soc),pair in pairs.items():
    if 'large' not in pair:
        continue
    s,h = pair['small'], pair['large']
    a,b = s['shape'],h['shape']
    i,j = convert(a['hi']),convert(b['lo']['suffix'])
    c = min(Q(1),convert(b['earliest'])/convert(a['latest']))
    assert b['lo'][0]>=0 and 0<i<j and c>0
    u = convert(s['sample_z'])*convert(a['norm'])
    v = convert(h['sample_z'])*convert(b['norm'])
    boundary = (c*j*u-i*v)/(i+c*j)
    assert c*(u-boundary)/i == (v+boundary)/j
    for e in map(Q,allowances):
        assert (c*(u-e)/i>(v+e)/j)==(e<boundary)
    groups[model,int(t),cell].append(max(Q(0),boundary))
    if model in ('CY','HAKADI'):
        sodium[model,cell,soc,int(t)] = max(Q(0),boundary)

with (base/'projects/charging/results/pulse_kinetics_voltage.csv').open() as f:
    records = list(csv.DictReader(f))
assert len(records)==len(groups)==47
cold = []
warm = []
for r in records:
    key = r['model'],int(r['T']),r['cell']
    vs = groups.pop(key)
    assert len(vs)==int(r['n'])
    for name,fun in [('min',min),('median',median),('max',max)]:
        assert abs(convert(r[name+'_mV'])-fun(vs)) < Q(51,10**10)
    for a in allowances:
        assert sum(v>Q(a) for v in vs)==int(r[f'above_{a}_mV'])
    if key[1]==10 and key[0] in ('CY','HAKADI'):
        cold.extend(vs)
    elif key[1]>10:
        warm.extend(vs)
    else:
        assert max(vs)==0
assert not groups
assert len(cold)==44 and len(warm)==288
for name, values in [('Cold sodium',cold),('All warmer',warm)]:
    print(name,len(values),'pairs')
    for a in allowances:
        print(a,'mV',sum(v>Q(a) for v in values))
print('Checked all 47 rows and six cutoffs per pair. Current envelopes and pulse selection are shared with the main analysis.')

print('Exploratory matched comparison at 1 mV per voltage change')
print('temperature model matches serials separated_at_10 separated_at_warmer')
for warmer in (20,25,30,35,45):
    for name in ('CY','HAKADI'):
        matched = [(cell,cold_limit,sodium[model,cell,soc,warmer])
                   for (model,cell,soc,t),cold_limit in sodium.items()
                   if t==10 and model==name and (model,cell,soc,warmer) in sodium]
        print(warmer,name,len(matched),len(set(c for c,x,y in matched)),
              sum(x>1 for c,x,y in matched),sum(y>1 for c,x,y in matched))

