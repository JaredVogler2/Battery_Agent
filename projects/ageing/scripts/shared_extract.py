"""A54–56. Bounds from feasible sample indices on the delivered-charge axis."""
import argparse
from pathlib import Path

import numpy as np

from cycling_energy import artifact
from voltage import table

BREAKS = (0.,.75,1.,1.5)
GRID = tuple(i/20 for i in range(1,31))
CHARGE_GUARD = 1e-10


def ranges(values,left,right):
    """Minima on closed index ranges, using overlapping powers of two."""
    left,right = np.asarray(left),np.asarray(right)
    if (np.any(left<0) or np.any(right>=len(values)) or
            np.any(right<left) or left.shape!=right.shape):
        raise ValueError('unsupported charge')
    length = right-left+1
    out = np.empty((len(left),values.shape[1]))
    step = 1
    block = values
    while step<=length.max():
        mask = (length>=step)&(length<2*step)
        out[mask] = np.minimum(block[left[mask]],block[right[mask]+1-step])
        block = np.minimum(block[step:],block[:-step])
        step *= 2
    return out


def path(h,current,v,temp,a=.024,end=1.5):
    """Cellwise V and temperature bounds between charge breakpoints."""
    h,current,v,temp = np.asarray([h,current,v,temp],dtype=float)
    if (h.ndim!=1 or not len(h) or not np.isfinite([h,current,v,temp]).all()
            or np.any(h<=0) or not np.isfinite([a,end]).all() or a<0 or
            np.any(current<=a) or end<=0):
        raise ValueError('invalid trace')
    low = np.cumsum(h*(current-a))-CHARGE_GUARD
    high = np.cumsum(h*(current+a))+CHARGE_GUARD
    if low[-1]<end:
        raise ValueError('charge not guaranteed')
    z = np.r_[0.,low,high,end]
    knots = np.unique(z[(z>=0)&(z<=end)])
    left = np.searchsorted(high,knots[:-1],side='right')
    right = np.searchsorted(low,knots[:-1],side='right')
    values = np.stack([v,-v,temp,-temp],axis=1)
    raw = ranges(values,left,right)
    return knots,raw*np.array([1,-1,1,-1])


def at(knots,levels,x):
    if not 0<x<=knots[-1]:
        raise ValueError('out of range')
    i = int(np.searchsorted(knots,x))-1
    if knots[i+1]==x and i+1<len(levels):
        return np.minimum(levels[i]*[1,-1,1,-1],levels[i+1]*[1,-1,1,-1])*[1,-1,1,-1]
    return levels[i]


def segment(knots,levels,x,y):
    if not 0<=x<y<=knots[-1]:
        raise ValueError('invalid interval')
    lengths = np.diff(np.clip(knots,x,y))
    return np.sum(lengths[:,None]*levels,axis=0)/(y-x)


def intervals(d):
    q,values = path(*d)
    for i,x in enumerate(BREAKS):
        for y in BREAKS[i+1:]:
            yield x,y,segment(q,values,x,y)
    for x in GRID:
        yield x,x,at(q,values,x)


def rows(audit,curves):
    for r in audit:
        key = r['record']
        if key not in curves or int(r['bad_temp']):
            continue
        for x,y,(a,b,c,d) in intervals(curves[key]):
            yield dict(cell=r['cell'],folder=r['folder'],role=r['role'],record=key,
                       x_Ah=x,y_Ah=y,lo_V=float(a)-.002,hi_V=float(b)+.002,
                       lo_C=float(c),hi_C=float(d))


def run(raw,write=False):
    from rate_extract import load
    source,curves = load(raw)
    artifact('audit',source,False,'rates')
    data = list(rows(table('rates_audit'),curves))
    artifact('windows',data,write,'shared')
    print('Verified',len(data),'interval and local bounds.')


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--raw',type=Path,required=True)
    p.add_argument('--write',action='store_true')
    args = p.parse_args()
    run(args.raw,args.write)
