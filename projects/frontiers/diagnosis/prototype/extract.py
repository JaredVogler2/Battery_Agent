"""F11 extract: Rehm et al., TUM 10.14459/2024mp1762675 (CC BY 4.0).

Derive elapsed times and within-arm voltage changes only. No MATs distributed.
"""
from pathlib import Path
import argparse
from collections import Counter
import csv
import io
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]/'charging'/'scripts'))
from rehm_impedance import records

TIMES = tuple(range(10,551,60))


def pulses(t,i):
    active = np.flatnonzero(abs(i)>.3)
    for group in np.split(active, np.flatnonzero(np.diff(active)>1)+1):
        if len(group)<2:
            continue
        a,b = int(group[0]), int(group[-1])
        if 9.9<=t[b]-t[a]<=10.1:
            yield a,b,float(np.median(i[group]))


def arm(t,v,i,b):
    """Count from last active sample, retaining cadence and alignment audit."""
    anchor = t[b]
    lo = max(b+1,int(np.searchsorted(t,anchor+.1)))
    if lo>=len(t):
        return 'short'
    indices = []
    for target in TIMES:
        j = int(np.searchsorted(t,anchor+target))
        j = min((k for k in (j-1,j) if lo<=k<len(t)),default=None,
                key=lambda k:abs(t[k]-anchor-target))
        if j is None or abs(t[j]-anchor-target)>.2:
            return 'clock'
        indices.append(j)
    stop = indices[-1]+1
    gaps = np.diff(t[b:stop])
    if min(gaps)<0 or max(gaps)>61 or t[lo]-anchor>.25:
        return 'gap'
    peak = max(abs(i[lo:stop]))
    if peak>.030:
        return 'current'
    times = [int(round((t[j]-anchor)*1e6)) for j in indices]
    changes = [int(round((v[indices[0]]-v[j])*1e7)) for j in indices]
    return times,changes,peak,max(gaps)


def pairs(t,v,i):
    t = (t-t[0])*3600
    if np.min(np.diff(t)) < 0:
        yield {'status':'reversal','rank':0,'count':0}
        return
    runs = list(pulses(t,i))
    count = sum(amp<0 for _,_,amp in runs)
    rank = 0
    for j,(a,b,amp) in enumerate(runs):
        if amp>=0:
            continue
        rank += 1
        out = dict(rank=rank,count=count,discharge_mA=round(-1000*amp,3))
        if j+1==len(runs) or runs[j+1][2]<=0:
            yield dict(out,status='no_charge')
            continue
        c,d,chg = runs[j+1]
        out.update(charge_mA=round(1000*chg,3),rest_s=round(t[c]-t[b],5))
        if not 599<=t[c]-t[b]<=601:
            yield dict(out,status='spacing')
            continue
        if abs(chg/(-amp)-1)>.02:
            yield dict(out,status='amplitude')
            continue
        down,up = arm(t,v,i,b),arm(t,v,i,d)
        failure = next((k+'_'+item for k,item in [('discharge',down),('charge',up)]
                        if isinstance(item,str)),None)
        if failure:
            yield dict(out,status=failure)
            continue
        for prefix, (times,dips,peak,gap) in [('d',down),('c',up)]:
            out[prefix+'_peak_mA'] = round(1000*peak,5)
            out[prefix+'_gap_s'] = round(gap,5)
            out[prefix+'_ticks_us'] = ' '.join(map(str,times))
            out[prefix+'_drops_100nV'] = ' '.join(map(str,dips))
        yield dict(out,status='ok')


def generate(root):
    rows = []
    for model,cell,temp,soc,t,v,i in records(root,kind='timeseries_raw'):
        if temp<=0:
            continue
        for r in pairs(t,v,i):
            rows.append(dict(model=model,cell=cell,temp_C=temp,soc=soc,**r))
    print(Counter(r['status'] for r in rows))
    text = io.StringIO()
    fields = list(dict.fromkeys(k for r in rows for k in r))
    writer = csv.DictWriter(text,fieldnames=fields,lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return text.getvalue()


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('root',type=Path)
    p.add_argument('--write',action='store_true')
    args=p.parse_args()
    table=generate(args.root)
    path=HERE/'paired.csv'
    if args.write:
        path.write_text(table)
    elif path.read_text()!=table:
        raise ValueError('stale '+str(path))
