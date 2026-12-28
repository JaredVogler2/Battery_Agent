"""A44. Sampled first passage with independent voltage boxes and per-file gain."""
import argparse
from collections import defaultdict
from itertools import product
from pathlib import Path

from capacity_extract import extract, prefix
from capacity_pairs import inventory
from cycling_energy import artifact
from voltage import table

CUTOFFS = (2.50,2.51,2.55,2.60,2.75,3.00)
SCENARIOS = ((0,0),(1,0),(1,1),(5,1))
EPS = 1e-12


def stops(curve,c,e,moving):
    """Possible indices and guaranteed support. Compare voltage at µV resolution."""
    choices = []
    for j,(_,_,v) in enumerate(curve[1:],1):
        if not moving:
            if v<=c:
                return [j],True
        else:
            if round(v-e,6)<=c:
                choices.append(j)
            if round(v+e,6)<=c:
                return choices,True
    return choices,False


def bounds(curve,j,c,e,moving):
    """Extrema of work to every charge knot conditional on a possible stop."""
    low,high = [(0.,0.,0.)],[(0.,0.,0.)]
    for i,(x,_,v) in enumerate(curve[1:j+1],1):
        a,b = v-e,v+e
        if moving:
            if i==j:
                b = min(b,c)
            else:
                a = max(a,c)
        for h,z in ((low,a),(high,b)):
            q,w,_ = h[-1]
            if x<=q:
                raise ValueError('charge must strictly increase')
            h.append((x,w+z*(x-q),z))
    return low,high


def average(h):
    x,w,_ = h[-1]
    return w/x


def extreme(h,x,b,fn):
    lo,hi = x/b,x*b
    qs = [lo,hi]+[z for z,_,_ in h if lo<z<hi]
    return fn((prefix(h,q)/q,q) for q in qs)


def margin(old,new,pct):
    ol,oh = old
    nl,nh = new
    Q,q = ol[-1][0],nl[-1][0]
    b = (100+pct)/(100-pct)
    full = average(nl)-average(oh)
    if q*b<Q:
        m,x = extreme(ol,q,b,min)
        return full,m-average(nh),'shorter',x
    if Q*b<q:
        m,x = extreme(nh,Q,b,max)
        return full,average(ol)-m,'longer',x
    return full,None,'equality',''


def options(curve,c,mv,mode):
    moving = mode=='moving'
    indices,supported = stops(curve,c,mv/1000,moving)
    return supported,{j:bounds(curve,j,c,mv/1000,moving) for j in indices}


def certify(old,new,pct):
    ok0,left = old
    ok1,right = new
    report = dict(old_stops=len(left),new_stops=len(right),status='unsupported',alignment='',
                  full_mV='',full_i='',full_j='',matched_mV='',matched_i='',matched_j='',prefix_Ah='')
    if not ok0 or not ok1:
        return report
    cases = [(*margin(left[i],right[j],pct),i,j) for i,j in product(left,right)]
    f,_,_,_,i,j = min(cases,key=lambda r:r[0])
    report.update(full_mV=1000*f,full_i=i,full_j=j,alignment='|'.join(sorted({x[2] for x in cases})))
    if any(x[1] is None for x in cases):
        report['status'] = 'failed'
    else:
        _,m,_,x,i,j = min(cases,key=lambda r:r[1])
        d = min(f,m)
        report.update(matched_mV=1000*m,matched_i=i,matched_j=j,prefix_Ah=x,
                      status='certified' if d>EPS else 'failed' if d< -EPS else 'tie')
    return report


def compute(folder):
    rows,curves = extract(folder)
    artifact('capacity_audit',rows,False,'a123')
    records = [r for r in inventory() if r['clean']]
    initial = {(r['cell'],arm):curves[r['record'],arm] for arm in 'ab'
               for r in records if not r['cycle']}
    if len(initial)!=6 or len(records)!=113:
        raise ValueError('A38 cohort')
    for r in records:
        for arm in 'ab':
            d = curves[r['record'],arm]
            if int(r[arm]['samples'])!=len(d)-1 or any(abs(v-round(v,6))>EPS for _,_,v in d):
                raise ValueError('review sampling or voltage precision')
    for c,(mv,pct),mode in product(CUTOFFS,SCENARIOS,('fixed','moving')):
        primary = {k:options(d,c,mv,mode) for k,d in initial.items()}
        for r in records:
            if not r['cycle']:
                continue
            for arm in 'ab':
                new = options(curves[r['record'],arm],c,mv,mode)
                yield dict(cutoff_V=c,mV=mv,gain_pct=pct,mode=mode,cell=r['cell'],
                           cycle=r['cycle'],record=r['record'],arm=arm,
                           **certify(primary[r['cell'],arm],new,pct))


def counts(rows):
    groups = defaultdict(list)
    for r in rows:
        for cell in (r['cell'],'all'):
            groups[r['cutoff_V'],r['mV'],r['gain_pct'],r['mode'],cell].append(r)
    for (v,mv,p,mode,cell),seq in groups.items():
        cases = defaultdict(list)
        for r in seq:
            cases[r['record']].append(r)
        if any(len(pair)!=2 for pair in cases.values()):
            raise ValueError('incomplete pair')
        yield dict(cutoff_V=v,mV=mv,gain_pct=p,mode=mode,cell=cell,traces=len(seq),
                   multiple=sum(max(int(r['new_stops']),int(r['old_stops']))>1 for r in seq),
                   equal_possible=sum('equality' in r['alignment'] for r in seq),
                   both=sum(all(r['status']=='certified' for r in pair) for pair in cases.values()),
                   **{k:sum(r['status']==k for r in seq) for k in ('certified','failed','tie','unsupported')})


def run(folder=None,write=False):
    if folder is not None:
        artifact('cases',list(compute(folder)),write,'cutoff')
    artifact('summary',list(counts(table('cutoff_cases'))),write,'cutoff')


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--raw',type=Path)
    p.add_argument('--write',action='store_true')
    args = p.parse_args()
    run(args.raw,args.write)
