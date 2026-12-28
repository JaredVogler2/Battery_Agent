"""Sharp exposure-weighted duty bounds, free initial offset, independent bands."""
from math import isfinite
from itertools import accumulate
from collections import defaultdict
import argparse

from instrument import LEVELS, terms
from analysis import profiles,read,scale,truth,group,run,fmt

TOL=1e-8


def feasible(lower,upper,caps):
    """Return exact extrema of end minus start and attaining trajectories."""
    if (not lower or len(lower)!=len(upper) or len(lower)!=len(caps)+1
        or any(not isfinite(a) for col in (lower,upper,caps) for a in col)
        or any(c<0 for c in caps) or any(a>b for a,b in zip(lower,upper))):
        raise ValueError('invalid intervals or increments')
    prefix=[0.]
    lo,hi=lower[0],upper[0]
    for a,b,c in zip(lower[1:],upper[1:],caps):
        prefix.append(prefix[-1]+c)
        lo,hi=max(lo,a),min(hi+c,b)
        if lo>hi+TOL:
            return None
    start_lo=max(a-x for a,x in zip(lower,prefix))
    start_hi=min(upper)
    # As late as possible for minimum total, as early as possible for maximum.
    # Enforce every future upper, equivalently every earlier lower.
    U=list(accumulate(reversed(upper),min))[::-1]
    L=list(accumulate(lower,max))
    largest=[start_lo]
    for u,c in zip(U[1:],caps):
        largest.append(min(u,largest[-1]+c))
    # A lower bound in the future may force earlier increments.
    smallest=[max(start_hi,max(lower))]
    for a,c in reversed(list(zip(L[:-1],caps))):
        smallest.append(max(start_hi,a,smallest[-1]-c))
    smallest.reverse()
    return (smallest[-1]-smallest[0],largest[-1]-largest[0],smallest,largest)


def required(lo,hi):
    """Smallest symmetric per-landmark relaxation admitting a common intercept."""
    return max(0.,(max(lo)-min(hi))/2)


def observations(raw,lo,method):
    for c,n in sorted(raw):
        if n%2:
            continue
        x,y,j,d,p=terms(raw[c,n-1],raw[c,n],scale(c),4.,lo,method=='meter')
        g=truth(n)
        e=[r-g*t for r,t in zip(d,j)]
        yield dict(cell=c,cycle=n,truth=g,j=j,d=d,required=required(e,e),
                   off=required(d,d),full_mAh=g*(j[-1]-j[0]))


def certificate(lo,hi,jlo,jhi,g,error):
    """With nonzero exposure widths, relax each increment independently outwards."""
    caps=[g*(v-u) for u,v in zip(jlo,jhi[1:])]
    den_lo=g*(jlo[-1]-jhi[0])
    den_hi=g*(jhi[-1]-jlo[0])
    if den_lo<=0:
        raise ValueError('no common positive length')
    low=[x-error for x in lo]
    high=[x+error for x in hi]
    path=feasible(low,high,caps)
    radius=required([x-g*y for x,y in zip(lo,jhi)],[x-g*y for x,y in zip(hi,jlo)])
    limit=max(0.,min(1.,(high[-1]-low[0])/den_lo))
    if not path:
        return dict(required=radius,minimum=None,maximum=None,endpoints_max=limit)
    return dict(required=radius,minimum=max(path[0]/den_hi,0.),
                maximum=min(path[1]/den_lo,1.),endpoints_max=limit)


def audit(raw):
    for low in (3.6,3.5):
        for method in ('meter','timing'):
            rows=list(observations(raw,low,method))
            for candidate in rows:
                c,n=candidate['cell'],candidate['cycle']
                g,j,d=candidate['truth'],candidate['j'],candidate['d']
                others=[r for r in rows if r['cell']!=c and r['cell']<53]
                similar=[r for r in others if r['truth']==g]
                for name,training in [('other811',others),('same_dose',similar)]:
                    worst=max(training,key=lambda x:x['required'])
                    error=worst['required']
                    v=certificate(d,d,j,j,g,error)
                    yield dict(cell=c,cycle=n,truth=g,low=low,method=method,reference=name,
                               budget=error,budget_cell=worst['cell'],budget_cycle=worst['cycle'],
                               null_cost=candidate['off'],expected=candidate['full_mAh'],
                               measured=d[-1]-d[0],**v)


def robust(raw):
    stress=defaultdict(dict)
    for r in read('stress'):
        stress[int(r['cell']),int(r['cycle'])][float(r['level'])]=[
            float(r[k]) for k in ('d_min','d_max','j_min','j_max')]
    for low in (3.6,3.5):
        rows=list(observations(raw,low,'meter'))
        for c,n in [(46,22),(53,24)]:
            row=next(r for r in rows if (r['cell'],r['cycle'])==(c,n))
            levels=[v for v in LEVELS if low<=v<=4.]
            a,b=[[stress[c,k][v] for v in levels] for k in (n-1,n)]
            dl=[u[0]-v[1] for u,v in zip(a,b)]
            du=[u[1]-v[0] for u,v in zip(a,b)]
            jl,ju=[v[2] for v in b],[v[3] for v in b]
            d,j=row['d'],row['j']
            training=[r for r in rows if r['cell']<53 and r['cell']!=c]
            for label,budget in [('other811',max(r['required'] for r in training)),
                                 ('same_dose',max(r['required'] for r in training
                                                  if r['truth']==row['truth'])),
                                 ('30mAh',30.),('60mAh',60.)]:
                for kind,inputs in [('central',(d,d,j,j)),('outer',(dl,du,jl,ju))]:
                    for scale_g in (.95,1.,1.05):
                        g=row['truth']*scale_g
                        yield dict(cell=c,cycle=n,low=low,assumed_mS=g,reference=label,budget=budget,
                                   mode=kind,**certificate(*inputs,g,budget))


def report():
    raw,_=profiles()
    return dict(bounds=fmt(list(audit(raw))),envelope=fmt(list(robust(raw))))


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--write',action='store_true')
    run(report(),p.parse_args().write)
