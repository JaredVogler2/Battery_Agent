"""Offline discharge comparator. The timing estimator uses only time and voltage."""
from bisect import bisect_left, bisect_right
from math import fsum, isfinite
from statistics import median
from typing import NamedTuple

LEVELS = tuple(x/100 for x in range(405,344,-5))


class Landmark(NamedTuple):
    level: float
    h: float             # elapsed h
    j: float             # V h
    jump: float          # V step at preceding large load
    ready: float         # actual seconds needed
    d: float = 0.        # only for control using a current meter
    relax: float = 0.    # only for short-rest control


def events(t,v):
    """Earlier pulse rule from ../intervention/voltage.py, also retaining jump size."""
    if len(t)!=len(v) or len(t)<2 or not all(isfinite(x) and isfinite(y) and y>0
                                             for x,y in zip(t,v)):
        raise ValueError('bad trace')
    if any(b<a for a,b in zip(t,t[1:])):
        raise ValueError('bad clock')
    fall=[a-b for a,b in zip(v,v[1:])]
    prev=-float('inf')
    for k,drop in enumerate(fall):
        start=t[k+1]
        if drop<.1-1e-10 or start<prev+250:
            continue
        if start+150>=t[-1]:
            break
        def band(a,b):
            return range(bisect_left(t,start+a)-1,bisect_right(t,start+b)-1)
        if not any(fall[i]<=-.1+1e-10 for i in band(25,38)):
            continue
        j=max(band(120,150),key=fall.__getitem__,default=None)
        if j is not None and fall[j]>=.01-1e-10:
            prev=start
            yield j,drop,t[bisect_right(t,start+150)]-t[0]


def interpolate(t,v,x):
    k=bisect_right(t,x)
    if not 0<k<len(t):
        raise ValueError('outside trace')
    return v[k-1]+(v[k]-v[k-1])*(x-t[k-1])/(t[k]-t[k-1])


def summarize(t,v,levels=LEVELS,delivery=None):
    """Interpolate between consecutive rest events, with no extrapolation."""
    hits=list(events(t,v))
    found={}
    j=[0.]
    for i in range(1,len(t)):
        j.append(j[-1]+(v[i]+v[i-1])*(t[i]-t[i-1])/7200)
    for level in levels:
        for k,(b,peak,ready) in enumerate(hits):
            if v[b]>level:
                continue
            if not k:
                break
            a,prev,_=hits[k-1]
            f=(v[a]-level)/(v[a]-v[b])
            def lerp(l,r):
                return l+f*(r-l)
            h=(lerp(t[a],t[b])-t[0])/3600
            d=lerp(delivery[a],delivery[b]) if delivery is not None else 0.
            relax=lerp(interpolate(t,v,t[a]-45),interpolate(t,v,t[b]-45))-level
            found[level]=Landmark(level,h,lerp(j[a],j[b]),lerp(prev,peak),ready,d,relax)
            break
    return found


def inner(x,y):
    return fsum(a*b for a,b in zip(x,y,strict=True))


def centered(xs):
    m=fsum(xs)/len(xs)
    return [x-m for x in xs]


def terms(ref,test,ma,hi=4.,lo=3.6,meter=False):
    keys=[v for v in LEVELS if lo<=v<=hi]
    if not isfinite(ma) or ma<=0 or len(keys)<2:
        raise ValueError('invalid levels or current')
    if any(k not in ref or k not in test for k in keys):
        return None
    x=[ref[k] for k in keys]
    y=[test[k] for k in keys]
    def charge(a):
        return a.d if meter else ma*a.h
    q=[charge(a) for a in x]
    delta=[r-charge(b) for r,b in zip(q,y)]
    j=[b.j for b in y]
    if any(b<=a for a,b in zip(j,j[1:])):
        return None
    coeff=[]
    for i,v in enumerate(keys):
        l,r=max(i-1,0),min(i+1,len(keys)-1)
        coeff.append(.001*v*(q[r]-q[l])/(keys[l]-keys[r]))
    return x,y,j,delta,coeff


def estimate(ref,test,ma,hi=4.,lo=3.6,meter=False,ohm=None):
    """g in mS, unknown starting offset. Project on centered exposure."""
    data=terms(ref,test,ma,hi,lo,meter)
    if not data:
        return None
    x,y,j,delta,p=data
    if ohm is None:
        # Specified external protocol scales, 4.725 A and 4.2 A upward load steps.
        ohm=median(a.jump for a in x)/(ma*.0065625)
    if ohm<0 or not isfinite(ohm):
        raise ValueError('invalid resistance')
    e=[a+ohm*b for a,b in zip(j,p)]
    z=centered(j)
    scale=inner(z,e)
    if scale<=0:
        return None
    g=inner(z,delta)/scale
    residual=[a-g*b for a,b in zip(delta,e)]
    return dict(raw_mS=g,offset_mAh=fsum(residual)/len(e),ohm=ohm,
                radius_mAh=(max(residual)-min(residual))/2,
                gain_mS_per_mAh=fsum(map(abs,z))/scale,ready_s=y[-1].ready)


def segment(ref,test,ma,hi=4.,lo=3.5,meter=False,bidirectional=False):
    """Two matched states. With unknown direction assume one ordinary leg."""
    data=terms(ref,test,ma,hi,lo,meter)
    if not data:
        return None
    x,y,j,d,_=data
    first,last=0,-1
    r=d[last]-d[first]
    span=(x[last].j-x[first].j if r<0 and bidirectional else j[last]-j[first])
    if span<=0:
        return None
    return dict(raw_mS=r/span,delta_mAh=r,exposure_Vh=span,ready_s=y[last].ready)


def csv_trace(path):
    import csv
    with open(path) as f:
        rows=csv.DictReader(f)
        if rows.fieldnames!=['seconds','volts']:
            raise ValueError('expected seconds,volts')
        t,v=zip(*[(float(r['seconds']),float(r['volts'])) for r in rows])
    return summarize(t,v)


if __name__=='__main__':
    import argparse
    import json
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('ordinary')
    parser.add_argument('test')
    parser.add_argument('--ma',required=True,type=float)
    parser.add_argument('--mode',choices=('segment','pulse','signed'),default='segment')
    args=parser.parse_args()
    traces=csv_trace(args.ordinary),csv_trace(args.test)
    result=(estimate(*traces,args.ma) if args.mode=='pulse' else
            segment(*traces,args.ma,bidirectional=args.mode=='signed'))
    print(json.dumps(result or {'status':'missing or invalid landmark'},indent=2))
