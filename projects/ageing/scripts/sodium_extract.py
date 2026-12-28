"""A39–41. Extract two full discharges per cycling check from Bahrke et al."""
import argparse
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
import csv
from hashlib import sha3_512
from itertools import groupby
from math import isfinite
from pathlib import Path
from statistics import median

from availability import inventory
from voltage_windows import observations
from cycling_energy import artifact, stamp

ENDPOINTS = ('cc','hold','2.0','2.5')


def records(path,ref):
    if sha3_512(path.read_bytes()).hexdigest()!=ref['sha3_512']:
        raise ValueError('checksum '+path.name)
    with path.open(encoding='latin1') as f:
        meta = {}
        for line in f:
            if line.startswith('~Time['):
                header = line.rstrip().split('\t')
                break
            k,_,v = line[1:].partition(':')
            meta[k] = v.strip()
        serial = meta['Battery serial'].replace('_','').removeprefix('MJBRe')
        if ('MJBRe'+serial!=ref['cell'] or stamp(meta['Start of Test'])!=ref['start'] or
                meta['Testchannel']!=ref['channel'] or
                [header[i] for i in (2,3,4,5,6,10,13,14,16)]!=
                ['t-Step[h]','Line','Command','U[V]','I[A]','Ah-Step','Wh-Step','T1[°C]','State']):
            raise ValueError('metadata or units')
        seq = [10,11,12,14,15,16,17,18,19,14,15,16,17,18]
        i = 0
        data = []
        for n,g in groupby(csv.reader(f,delimiter='\t'),key=lambda r:int(r[3])):
            if n<10 and i==0:
                continue
            if n!=seq[i]:
                raise ValueError('sequence')
            if n in (17,18):
                data.append(list(g))
            i += 1
            if i==len(seq):
                return data
        raise ValueError('incomplete test')


def integrate(rows):
    q = w = prev = 0.
    points = []
    gaps,amps = [],[]
    jumps = []
    for r in rows:
        t,v,a,cq,cw,temp = (float(r[k]) for k in (2,5,6,10,13,14))
        if r[4]!='Discharge' or t<prev or not all(map(isfinite,(t,v,a,cq,cw,temp))):
            raise ValueError('invalid step')
        dt = t-prev
        q -= a*dt
        w -= a*dt*v
        points.append((q,w,v,-cq,-cw))
        amps.append(-a)
        gaps.append(dt*3600)
        if len(points)>1:
            jumps.append(points[-2][3]+cq)
        prev = t
    return points,dict(duration_s=t*3600,peak_dt_s=max(gaps),median_A=median(amps),
                       min_A=min(amps),cutoff_V=v,start_C=float(rows[0][14]),end_C=temp,
                       rollback_mAh=1000*max([0.]+jumps),states='|'.join(sorted({r[16] for r in rows})))


def parse(job):
    folder,ref = job
    data = records(folder/ref['record'],ref)
    results = []
    for arm,(a,b) in enumerate((data[:2],data[2:]),1):
        main,mc = integrate(a)
        tail,tc = integrate(b)
        q,w,_,cq,cw = main[-1]
        full = main+[(q+x,w+y,v,cq+u,cw+z) for x,y,v,u,z in tail]
        _,_,_,ah,wh = full[-1]
        error_pct = 100*max(abs(s[-1][i]-s[-1][i+3])/denom
                            for s in (main,tail) for i,denom in enumerate((ah,wh)))
        if arm==2 and abs(wh-float(ref['ref_Wh']))>1e-8:
            raise ValueError('A16 identity')
        row = dict(cell=ref['cell'],protocol=ref['protocol'],record=ref['record'],arm=arm,
                   start=ref['start'],channel=ref['channel'],a16=ref['excluded'],error_pct=error_pct,
                   **mc,**{'hold_'+k:v for k,v in tc.items()})
        curves = {}
        for name in ENDPOINTS:
            if name in ('cc','hold'):
                pts = main if name=='cc' else full
            else:
                idx = next((j for j,r in enumerate(main) if r[2]<=float(name)),None)
                if idx is None:
                    continue
                pts = main[:idx+1]
            curve = [(0.,0.,pts[0][2])]
            for x,y,v,_,_ in pts:
                if x!=curve[-1][0]:
                    curve.append((x,y,v))
            curves[name] = (curve,pts[-1][3],pts[-1][4])
        results.append((row,curves))
    return results


def load(folder):
    refs = sorted(inventory()[1],key=lambda r:(r['cell'],r['start']))
    with ProcessPoolExecutor(max_workers=4) as pool:
        return [p for batch in pool.map(parse,((folder,r) for r in refs),chunksize=4) for p in batch]



def tables(data):
    batches = defaultdict(list)
    audit = []
    for _,group in groupby(data,key=lambda x:x[0]['record']):
        pair = list(group)
        if [r['arm'] for r,_ in pair]!=[1,2]:
            raise ValueError('missing repeat')
        failures = []
        for r,c in pair:
            if set(c)!=set(ENDPOINTS):
                raise ValueError('missing endpoint')
            if not (.62<r['median_A']<.63 and 1.48<r['cutoff_V']<1.52 and
                    max(r['peak_dt_s'],r['hold_peak_dt_s'])<21):
                raise ValueError('review step conditions')
            if r['error_pct']>.5:
                failures.append('meter')
            for end in ('cc','hold'):
                curve = c[end][0]
                back = sum(max(0.,a[0]-b[0]) for a,b in zip(curve,curve[1:]))
                r[end+'_reverse_mAh'] = 1000*back
                if back:
                    failures.append(end)
        flags = sorted(set(failures))
        for r,c in pair:
            r['excluded_pair'] = '|'.join(flags)
            audit.append(r)
            batches[r['cell'],r['arm']].append((r,c))
    if len(batches)!=66 or len(audit)!=1636:
        raise ValueError('inventory')
    scores = []
    for items in batches.values():
        if len({r['protocol'] for r,c in items})!=1:
            raise ValueError('mixed serial')
        paired = [(r,c) for r,c in items if not r['excluded_pair']]
        for key,batch,ends in (
                ('paired',paired,ENDPOINTS),
                ('a16',[(r,c) for r,c in paired if not r['a16']],('cc','hold')),
                ('cc_only',[(r,c) for r,c in items if r['excluded_pair'] in ('','hold')],('cc',)),
                ('short_gaps',[(r,c) for r,c in paired if max(r['peak_dt_s'],r['hold_peak_dt_s'])<15],('cc','hold'))):
            if len(batch)<2:
                if key=='a16':
                    continue
                raise ValueError('too few visits')
            scores.extend(observations(key,batch,ends))
    return audit,scores


def run(folder,write=False):
    audit,comparisons = tables(load(folder))
    artifact('audit',audit,write,'sodium_window')
    artifact('comparisons',comparisons,write,'sodium_window')
    print('Checked',len(audit),'discharges and',len(comparisons),'window comparisons.')


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--raw',type=Path,required=True)
    p.add_argument('--write',action='store_true')
    args = p.parse_args()
    run(args.raw,args.write)
