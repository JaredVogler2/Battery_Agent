"""C61–62. Cross-rate inequalities for arbitrary joint area and diffusion scaling."""
import argparse
from bisect import bisect_left,bisect_right
from fractions import Fraction as Q
from itertools import product,accumulate
from pathlib import Path

from facet_capacity import read, mean, OUT
from size_response import ranges, table

CROSS = OUT/'scaling_bounds.csv'
STRESS = OUT/'scaling_stress.csv'
COEF = OUT/'scaling_support.csv'
U,V = Q(5,8),Q(3,8)
N,M = Q('.24'),Q('.985')
LO,HI = Q('.89'),Q('.98')


def squared_edges(ds):
    d = [Q(str(x)) for x in ds]
    if not 0<d[0] or any(a>=b for a,b in zip(d,d[1:])):
        raise ValueError('need increasing positive labels')
    return [d[0]**3/d[1],*(x*y for x,y in zip(d,d[1:])),d[-1]**3/d[-2]]


def envelope(ds,counts,rounded):
    edges = squared_edges(ds)
    if len(ds)!=len(counts):
        raise ValueError('weights mismatch')
    interval = ranges(counts,rounded)
    sums = [interval(0,i) for i in range(len(ds)+1)]
    # Lower bound includes only channels ending strictly below the cut.
    def lower(x):
        return sums[bisect_left(edges,x,1)-1][0]
    def upper(x):
        return sums[bisect_right(edges,x,0,len(ds))][1]
    return lower,upper


def support(ds,a,b,rounded,low=LO,high=HI):
    """Rate ratio <= high for the first inequality, >= low for the second."""
    if not 0<low<=high<=1:
        raise ValueError('bad split')
    la,ua = envelope(ds,a,rounded)
    lb,ub = envelope(ds,b,rounded)
    edges = squared_edges(ds)[:-1]
    # Cut coordinate x is squared diameter. Only upward jumps can maximize.
    slow = max([Q(0)]+[U*ua(x)+V*ua(x/5)-lb(x/high) for v in edges for x in (v,5*v)])
    fast = max([Q(0)]+[ub(x)-N*lb(10*x)-M*la(low**2*x) for x in edges])
    return slow,fast


def bounds(A,B,limits,cap_over_gain,baseline=0):
    """Necessary additive error in reported units, for arbitrary B/A mass gain."""
    slow,fast = limits
    p = U*A[baseline]+V*A[1]-cap_over_gain*slow
    y = B[baseline]
    z = B[5]-N*B[2]
    x = M*A[5]+cap_over_gain*fast
    if min(p,y,x,z)<=0:
        raise ValueError('positive terms needed for gain test')

    def early(k):
        return (p-k*y)/(1+k)

    def late(k):
        return (k*z-x)/(M+k*(1+N))

    # For any split in the overlap one of the two inequalities applies.
    # The larger lower bound is found near the crossing or at an endpoint.
    l,r = LO,HI
    for _ in range(36):
        mid = (l+r)/2
        if early(mid)>late(mid):
            l = mid
        else:
            r = mid
    k = max([LO,HI,l,r],key=lambda q:min(early(q),late(q)))
    floor = max(Q(0),min(early(k),late(k)))
    return dict(slow_min_ratio=p/y,fast_max_ratio=x/z,split=k,
                uniform_floor=floor,fixed_mass_floor=max(Q(0),late(Q(1))),
                one_pct_floor=max(Q(0),late(Q(99,101))))


def groups(blocks):
    first,second = [list(zip(*(pair[i] for pair in blocks))) for i in range(2)]
    yield 'means',[(tuple(map(mean,zip(*first))),tuple(map(mean,zip(*second))))]
    yield 'pairs',list(product(first,second))
    def deleted(rows):
        return [tuple(map(mean,zip(*(rows[:j]+rows[j+1:])))) for j in range(len(rows))]
    yield 'delete',list(product(deleted(first),deleted(second)))


def render(path):
    ds,a,b,blocks,_ = read(path)
    certificates,stress,constants = [],[],[]
    for rounding in (False,True):
        scenario = 'rounded' if rounding else 'nominal'
        limits = support(ds,a,b,rounding)
        constants.append(dict(shares=scenario,slow_support=limits[0],fast_support=limits[1]))
        for baseline in (0,6):
            for cap in (280,320,640):
                label = dict(shares=scenario,low=('start' if not baseline else 'return'),
                             cap_over_gain=cap)
                for group,tests in groups(blocks):
                    rows = [bounds(A,B,limits,cap,baseline) for A,B in tests]
                    if group=='means':
                        certificates.append(dict(**label,**rows[0]))
                    stress.append(dict(**label,group=group,n=len(rows),
                                excluded=sum(r['uniform_floor']>0 for r in rows),
                                min_floor=min(r['uniform_floor'] for r in rows),
                                min_fixed_mass=min(r['fixed_mass_floor'] for r in rows)))
    return {CROSS:table(certificates),STRESS:table(stress),COEF:table(constants)}


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('workbook',type=Path)
    parser.add_argument('--write',action='store_true')
    args = parser.parse_args()
    for name,data in render(args.workbook).items():
        if args.write:
            name.write_text(data)
        elif name.read_text()!=data:
            raise SystemExit('stale '+name.name)
        print(name.name,len(data.splitlines())-1,'rows')
