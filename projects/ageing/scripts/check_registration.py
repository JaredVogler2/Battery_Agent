"""A65 independent replay using sufficient derivative signs on the 268 real paths."""
import argparse
from hashlib import sha3_512
from itertools import groupby
from pathlib import Path
from statistics import mean

import numpy as np

from availability import inventory
from voltage import table


def inspect(q,v):
    """All means on the tested windows exceed any possible last voltage."""
    if q[0]!=0 or q[-1]<.495 or not np.all(np.diff(q)>0) or v.min()<=0:
        raise ValueError('invalid path')
    initial = v[q[:-1]<=.030].min()
    final = v[(q[1:]>=.495)&(q[:-1]<=.540)].max()
    mean_floor = np.diff(np.clip(q,.030,.495))@v/.506
    if min(initial,mean_floor)<=final:
        raise ValueError('monotonicity requires review')
    return initial-final,mean_floor-final


def read(path,digest):
    if sha3_512(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path.name)
    with path.open(encoding='latin1') as stream:
        names = next(s for s in stream if s.startswith('~Time[')).strip().split('\t')
        cols = [names.index(k) for k in ('t-Step[h]','U[V]','I[A]')]
        paths = []
        for n,group in groupby((x.split('\t') for x in stream if x.strip()),
                               key=lambda row:int(row[names.index('Line')])):
            if n in (17,54,56):
                t,v,i = np.array([[float(row[j]) for j in cols] for row in group]).T
                dq = (1 if n==54 else -1)*i*np.diff(t,prepend=0)
                if dq.min()<0:
                    raise ValueError('reverse')
                if n==54:
                    dq,v = dq[::-1],v[::-1]
                paths.append((np.r_[0.,np.cumsum(dq[dq>0])],v[dq>0]))
    if len(paths)!=4:
        raise ValueError('unexpected paths')
    return paths


def corner(curve,hi,offset,gain):
    g = 1+gain if hi else 1-gain
    skip = 0 if hi else offset/1000
    q,v = curve
    if skip/g>.030 or (skip+.5)/g>min(.54,q[-1]) or .5/g<.495 or .5/g>.506:
        raise ValueError('support')
    return np.diff(np.clip(q*g,skip,skip+.5))@v/.5+(.002 if hi else -.002)


def run(raw):
    refs = {r['record']:r['sha3_512'] for r in inventory()[1]}
    pairs = {cohort:[(r['first_record'],r['last_record']) for r in table('sodium_rate_screen')
                     if r['cohort']==cohort and r['width_Ah']=='0.5']
             for cohort in ('primary','counter')}
    needed = {key for batch in pairs.values() for pair in batch for key in pair}
    curves = {key:read(raw/key,refs[key]) for key in sorted(needed)}
    margins = np.array([inspect(q,v) for paths in curves.values() for q,v in paths])
    print('Checked',len(margins),'paths. Minimum voltage margins',margins.min(axis=0),'V.')
    errors = []
    for r in table('sodium_rate_registration'):
        for h,y in (('lo_mAh','at_lo_mV'),('hi_mAh','at_hi_mV')):
            if not r[h]:
                continue
            bounds = []
            for pair in pairs[r['cohort']]:
                changes = []
                for j in {'first':[0],'second':[1],'either':[0,1]}[r['repeat']]:
                    gap = []
                    for i,key in enumerate(pair):
                        x = curves[key]
                        args = float(r[h]),float(r['gain'])
                        gap.append(corner(x[3 if r['metric']=='G' else 2],i==0,*args)
                                   -corner(x[j],i==1,*args))
                    changes.append(gap)
                bounds.append(min(g[1] for g in changes)-max(g[0] for g in changes))
            got = 1000*mean(bounds)
            errors.append(abs(got-float(r[y])))
            if (got>0)!=(h=='lo_mAh') or not errors[-1]<1e-6:
                raise ValueError((r,got))
    print('Verified',len(errors),'registration endpoints. Maximum error',max(errors),'mV.')


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--raw',type=Path,required=True)
    run(p.parse_args().raw)
