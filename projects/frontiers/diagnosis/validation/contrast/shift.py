"""Constant conductance compatible with all bounded errors and arbitrary shift."""
from itertools import combinations
from math import fsum,isfinite,inf
import argparse

from analysis import profiles,group,scale,truth,run,fmt
from instrument import terms


def reduced(j,d,p=None):
    """Yield zero-offset, zero-p contrasts with unit L1 norm, as (indices,wD,wJ)."""
    if len(j)<2 or len(j)!=len(d) or p is not None and len(p)!=len(j):
        raise ValueError('inconsistent series')
    if not all(map(isfinite,[*j,*d,*(p if p is not None else [])])):
        raise ValueError('nonfinite series')
    for a,b in combinations(range(len(j)),2):
        if p is None or p[a]==p[b]:
            yield (a,b),.5*(d[b]-d[a]),.5*(j[b]-j[a])
    if p is None:
        return
    for a,b,c in combinations(range(len(j)),3):
        x,y=p[b]-p[c],p[c]-p[a]
        norm=abs(x)+abs(y)+abs(p[a]-p[b])
        if not norm:
            continue
        def dot(col):
            return (x*(col[a]-col[c])+y*(col[b]-col[c]))/norm
        yield (a,b,c),dot(d),dot(j)


def interval(w,error):
    if error<0 or not isfinite(error):
        raise ValueError('invalid radius')
    lo,hi=0.,inf
    weakest=None
    for key,d,j in w:
        if j<0:
            j,d=-j,-d
        if not j:
            if abs(d)>error+1e-8:
                return None
            continue
        limit=(d+error)/j
        if limit<hi:
            hi,weakest=limit,key
        lo=max(lo,(d-error)/j)
    return None if lo>hi+1e-8 else (lo,max(lo,hi),weakest)


def needed(w,g):
    return max((abs(d-g*j),key) for key,d,j in w)


def observations(raw,lo,meter,free):
    for c,n in sorted(raw):
        if n%2:
            continue
        x,y,j,d,p=terms(raw[c,n-1],raw[c,n],scale(c),4.,lo,meter)
        g=truth(n)
        w=list(reduced(j,d,p if free else None))
        cost,key=needed(w,g)
        yield dict(cell=c,cycle=n,truth=g,required=cost,null_cost=needed(w,0.)[0],
                   witnesses=w,levels=[q.level for q in x],key=key)


def intervals(raw):
    for lo in (3.6,3.5):
        for meter in (True,False):
            for free in (False,True):
                records=list(observations(raw,lo,meter,free))
                for case in records:
                    c,n,g=case['cell'],case['cycle'],case['truth']
                    others=[r for r in records if r['cell']!=c and group(r['cell'])=='811']
                    for label,training in [('other811',others),
                                           ('same_dose',[u for u in others if u['truth']==g])]:
                        worst=max(training,key=lambda r:r['required'])
                        budget=worst['required']
                        def levels(key):
                            return '/'.join(str(case['levels'][k]) for k in key) if key else ''
                        sol=interval(case['witnesses'],budget)
                        lower,upper,key=sol or (None,None,None)
                        yield dict(cell=c,cycle=n,truth=g,low=lo,
                                   method='meter' if meter else 'timing',
                                   shift='free' if free else 'none',reference=label,
                                   required=case['required'],null_cost=case['null_cost'],
                                   certificate=levels(case['key']),budget=budget,
                                   budget_cell=worst['cell'],budget_cycle=worst['cycle'],
                                   lower=lower,upper=upper,upper_witness=levels(key))


def report():
    raw,_=profiles()
    return dict(shift=fmt(list(intervals(raw))))


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--write',action='store_true')
    run(report(),p.parse_args().write)
