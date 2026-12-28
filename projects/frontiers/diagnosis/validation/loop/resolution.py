"""Lower bounds preserving integration-error cancellation between markers."""
from csv import DictReader
from collections import defaultdict
from itertools import combinations, product
from typing import NamedTuple
from math import inf
from integrate import HERE, write_or_check
from audit import LEVELS, check


class Record(NamedTuple):
    v: float
    qlo: float
    qhi: float
    jlo: float
    jhi: float


def inputs():
    runs=defaultdict(list)
    with (HERE/'moments.csv').open() as f:
        for row in DictReader(f):
            v,q,j,u,w=map(float,(row[k] for k in ('v','q','j','err_q','err_j')))
            runs[int(row['cell']),int(row['cycle'])].append(Record(v,q-u,q+u,j-w,j+w))
    for arr in runs.values():
        check(all(x.v>y.v and all(a<b for a,b in zip(x[1:],y[1:]))
                  for x,y in zip(arr,arr[1:])),'event monotonicity')
    return runs


def mark(arr,v):
    for x,y in zip(arr,arr[1:]):
        if y.v<=v<=x.v:
            t=(x.v-v)/(x.v-y.v)
            return Record(*(a+(b-a)*t for a,b in zip(x,y)))
    raise ValueError('outside support')


def increments(arr,lo,hi):
    """Voltage thresholds in [v+lo,v+hi] mV. Include any shared error once."""
    first=[mark(arr,(v+hi)/1000) for v in LEVELS]
    last=[mark(arr,(v+lo)/1000) for v in LEVELS]
    pairs={}
    for i,j in combinations(range(len(LEVELS)),2):
        ql=first[j].qlo-last[i].qlo
        qh=last[j].qhi-first[i].qhi
        jl=first[j].jlo-last[i].jlo
        jh=last[j].jhi-first[i].jhi
        check(0<ql<=qh and 0<jl<=jh,'order')
        pairs[i,j]=(ql,qh,jl,jh)
    slopes=[]
    for i,v in enumerate(LEVELS):
        a,b=max(0,i-1),min(len(LEVELS)-1,i+1)
        scale=v/(1000*(LEVELS[a]-LEVELS[b]))
        low,high=pairs[a,b][:2]
        slopes.append((low*scale,high*scale))
    return pairs,slopes


def certificate(a,b,ohm,cap):
    x,p=a
    y,_=b
    gmin=1000/(1.05*ohm)
    gmax=1000/(.95*ohm)
    off,on={},{}
    for i,j in x:
        vl,vh=x[i,j][:2]
        ul,uh,jl,jh=y[i,j]
        off[i,j]=max(vl-uh,ul-vh,0.)
        on[i,j]=0.
        # ΔY too small for a fully active interval even with the smallest p rise.
        if cap<inf or p[j][0]>=p[i][1]:
            edge=min(0.,p[j][0]-p[i][1])
            low=jl+(cap*edge if edge else 0.)
            on[i,j]=max(on[i,j],min(gmin*low,gmax*low)-vh+ul)
        # Or too large even with maximal p rise.
        if cap<inf or p[j][1]<=p[i][0]:
            edge=max(0.,p[j][1]-p[i][0])
            high=jh+(cap*edge if edge else 0.)
            on[i,j]=max(on[i,j],vl-uh-gmax*high)

    def extremes(values):
        m=len(LEVELS)
        before,after=[0.]*(m+1),[0.]*(m+1)
        for (i,j),v in values.items():
            if v>before[j+1]:
                before[j+1]=v
            if v>after[i]:
                after[i]=v
        for k in range(m):
            before[k+1]=max(before[k+1],before[k])
            after[m-k-1]=max(after[m-k-1],after[m-k])
        return before,after

    # A single cut puts all active markers on the same side.
    a,b=extremes(on)
    c,d=extremes(off)
    return a[-1]/2,min(min(max(i,j),max(k,l))
                       for i,j,k,l in zip(a,d,c,b))/2


def partition(peak,total,n):
    for i in range(n):
        residual=total-peak
        yield -peak+2*peak*i/n-residual,-peak+2*peak*(i+1)/n+residual


def analyze(runs):
    # 3 mV total threshold uncertainty with an increasing shared component.
    # The integrated voltage retains the larger ±3 mV at all settings.
    for c,n,ohms in [(46,22,50),(53,24,30)]:
        for total,peak,count,together in [(0,0,1,False),(1,0,1,False),(2,0,1,False),
                (3,0,1,False),(3,2,30,True),(3,2,30,False),(3,3,30,True),(3,3,30,False),
                (3,2.6,100,True),(3,2.5,100,True)]:
            idx=range(count)
            left,right=([increments(runs[c,k],lo,hi)
                         for lo,hi in partition(peak,total,count)] for k in (n-1,n))
            for cap in [0.,.08,inf]:
                pairs=zip(idx,idx) if together else product(idx,idx)
                costs=[certificate(left[i],right[j],ohms,cap) for i,j in pairs]
                yield dict(cell=c,cycle=n,total_mV=total,bias_mV=peak,bins=count,
                           same_bias=int(together),cap=cap,
                           constant_on_lower=min(t for t,_ in costs),
                           one_switch_lower=min(e for _,e in costs))


def verify(write=False):
    write_or_check('resolution.csv',analyze(inputs()),write)


if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--write',action='store_true')
    verify(p.parse_args().write)
