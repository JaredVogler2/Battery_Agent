"""C58–59. One-turn diameter laws and the variation required by rate data."""
import argparse
import csv
from fractions import Fraction as Q
from itertools import accumulate
from io import StringIO
from pathlib import Path
from facet_capacity import RATES, OUT, read, mean, hull, facets, ceiling


def ranges(counts,rounded):
    """Attainable lower and upper mass of a consecutive subset, [i,j)."""
    if rounded:
        total = 20000
        low,high = [max(0,c-1) for c in counts],[c+1 for c in counts]
    else:
        total = sum(counts)
        low = high = counts
    l,h = [list(accumulate(v,initial=0)) for v in (low,high)]
    if not l[-1]<=total<=h[-1] or min(low)<0 or total<=0:
        raise ValueError('infeasible shares')
    def get(i,j):
        if j<=i:
            return Q(0),Q(0)
        lower,upper = l[j]-l[i],h[j]-h[i]
        return Q(max(lower,total-h[-1]+upper),total),Q(min(upper,total-l[-1]+lower),total)
    return get


def masks(a,b,rounded):
    if len(a)!=len(b):
        raise ValueError('mismatched channels')
    A,B = ranges(a,rounded),ranges(b,rounded)
    peak = {(Q(0),Q(0)),(Q(1),Q(1))}
    valley = peak.copy()
    for i in range(len(a)):
        for j in range(i,len(a)):
            peak.add((A(i+1,j)[0],B(i,j+1)[1]))
            valley.add((1-A(i,j+1)[1],1-B(i+1,j)[0]))
    return peak,valley




def variation_support(a,b,m,t,split=None):
    """Max B - m*A for a binary mask, minus t per change of mask value."""
    off = on = Q(0)
    for j,(x,y) in enumerate(zip(a,b,strict=True)):
        # Choose the first mask state in this channel, then the last.
        start0,start1 = max(off,on-t),max(on,off-t)
        down = -m*x if split==(j,'AB') else y
        up = -m*x if split==(j,'BA') else y
        off,on = max(start0,start1-t+down),max(start1+y-m*x,start0-t+up)
    return max(off,on)


def variation(a,b,rounded,x,y,cap):
    # Numerical searches proposed these dual pairs. Any m>=0,t>0 works.
    if rounded:
        a,b = [Q(max(0,v-1),20000) for v in a],[Q(v+1,20000) for v in b]
        m,t = Q('1.042937'),Q('.1069')
    else:
        a,b = [Q(v,sum(a)) for v in a],[Q(v,sum(b)) for v in b]
        m,t = Q('1.034487'),Q('.106614')
    support = variation_support(a,b,m,t)
    return m,t,support,max(Q(0),(y-m*x-cap*support)/t)


def density_lower(chain,x,y,cap):
    """Necessary ratio of largest to smallest effective mass per volume."""
    def allowed(ratio):
        high = cap*ratio*x/(cap+(ratio-1)*x)
        low = cap*y/(cap*ratio-(ratio-1)*y)
        return low<=ceiling(chain,high,cap)

    if allowed(1):
        return Q(1)
    lo,hi = Q(1),Q(4)
    if not allowed(hi):
        raise ArithmeticError('density search outside bracket')
    for _ in range(30):
        mid = (lo+hi)/2
        if allowed(mid):
            hi = mid
        else:
            lo = mid
    return lo


def shape_constraints(chain,x,y,cap):
    """Lower limits on the ceiling and on symmetric capacity errors."""
    height = max([x,y]+[(y-m*x)/b for m,b in facets(chain) if b])
    if any(not b and y>m*x for m,b in facets(chain)):
        raise ValueError('no finite ceiling')
    delta = max([Q(0)]+[(y-m*x-cap*b)/(y+m*x) for m,b in facets(chain)])
    return height,delta,density_lower(chain,x,y,cap)


def as_text(v):
    if not isinstance(v,Q):
        return v
    return f'{float(v):.8f}'


def table(rows):
    out = StringIO()
    writer = csv.DictWriter(out,fieldnames=rows[0],lineterminator='\n')
    writer.writeheader()
    for row in rows:
        writer.writerow({k:as_text(v) for k,v in row.items()})
    return out.getvalue()


def sharp(a,b,x,y,cap=Q(280)):
    """Exact nominal proof by splitting on the order in channel 54 (zero-based)."""
    a,b = [Q(v,sum(a)) for v in a],[Q(v,sum(b)) for v in b]
    alpha,beta,gamma = sum(a[:53]),sum(b[:54]),sum(b[54:56])
    first = x/alpha
    second = (y-beta*first)/gamma
    if not 0<first<=cap or not 0<second<=cap:
        raise ArithmeticError('invalid two-turn example')
    if alpha*first!=x or beta*first+gamma*second!=y:
        raise ArithmeticError('inexact example')
    variation = first+2*second
    penalty = gamma/2
    for order,m,t in [('AB',(beta-penalty)/alpha,penalty),
                      ('BA',Q('1.02958965'),Q('.10424595'))]:
        if min(m,t)<=0:
            raise ArithmeticError('invalid dual')
        support = variation_support(a,b,m,t,(54,order))
        low = (y-m*x-cap*support)/t
        if low<variation or (order=='AB' and low!=variation):
            raise ArithmeticError('lower and upper fail to meet')
        yield dict(order=order,multiplier=m,penalty=t,support=support,
                   branch_lower=low,first=first,second=second,attained_variation=variation)


def deletion(chain,A,B):
    pairs = [y-ceiling(chain,x) for x in A for y in B]
    reduced = [mean(B[:i]+B[i+1:])-ceiling(chain,mean(A[:j]+A[j+1:]))
               for i in range(len(B)) for j in range(len(A))]
    return dict(pair_exclusions=sum(v>0 for v in pairs),
                deletion_exclusions=sum(v>0 for v in reduced),
                deletion_min=min(reduced),deletion_max=max(reduced))



def render(path):
    _,a,b,blocks,_ = read(path)
    ratios,shapes = [],[]
    for rounded in (False,True):
        label = 'rounded' if rounded else 'nominal'
        peak,valley = masks(a,b,rounded)
        laws = {s:hull(pts) for s,pts in [('peak',peak),('valley',valley)]}
        for limit in (280,320):
            cap = Q(limit)
            for rate,(A,B) in zip(RATES,blocks,strict=True):
                for group,x,y in [('mean',mean(A),mean(B)),('closest',max(A),min(B))]:
                    m,t,c,v = variation(a,b,rounded,x,y,cap)
                    ratios.append(dict(shares=label,rate=rate,comparison=group,cap=limit,
                                       multiplier=m,penalty=t,support=c,variation_floor=v))
                    for law,chain in laws.items():
                        high = ceiling(chain,x,cap)
                        height,delta,rho = shape_constraints(chain,x,y,cap)
                        shapes.append(dict(shares=label,rate=rate,comparison=group,cap=limit,
                                           shape=law,gap=y-x,
                                           unconditional=cap*max(j-i for i,j in chain),
                                           conditional=high-x,excess=y-high,min_cap=height,
                                           correction_floor_pct=100*delta,
                                           density_ratio_floor=rho))
    peak,valley = masks(a,b,True)
    stress = [dict(rate=rate,shape=law,**deletion(hull(pts),A,B))
              for rate,(A,B) in zip(RATES,blocks,strict=True)
              for law,pts in [('peak',peak),('valley',valley)]]
    x,y = map(mean,blocks[RATES.index('10')])
    return {'size_turn.csv':table(shapes),'size_variation.csv':table(ratios),
            'size_order.csv':table(list(sharp(a,b,x,y))),'size_exclusion.csv':table(stress)}


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('workbook',type=Path)
    parser.add_argument('--write',action='store_true')
    args = parser.parse_args()
    for name,data in render(args.workbook).items():
        if args.write:
            (OUT/name).write_text(data)
        elif (OUT/name).read_text()!=data:
            raise SystemExit('stale '+name)
        print(name,len(data.splitlines())-1,'rows')
