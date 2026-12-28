"""C60. Uniform errors for scale collapse over all horizontal shifts.

For each material threshold, count every rate's contributing mass. A finite
mixture of these vectors is a nonincreasing local capacity law. An interval
of rate shifts is relaxed to the union of achievable threshold vectors.
"""
import argparse
from bisect import bisect_left
from math import isqrt
from dataclasses import dataclass
from fractions import Fraction as Q
from itertools import pairwise
from pathlib import Path

from facet_capacity import OUT, RATES, mean, read
from scaling_bounds import squared_edges, groups
from size_response import table

R = tuple(Q(v) for v in RATES[:6])
TOL = Q('0.00001')
CAP = 280
SCALE = 10**11
OUTPUT = OUT/'rate_collapse.csv'
FIT = OUT/'rate_intervals.csv'
LOG = OUT/'rate_cover.csv'
POSITIONS = Path(__file__).with_name('rate_staircases.json')


@dataclass
class Curve:
    start: tuple
    low: tuple
    high: tuple


def build(ds,counts,p,mode):
    """All right-continuous threshold states with squared load keys."""
    if p not in (1,2) or mode not in ('label','bands'):
        raise ValueError('unknown scaling')
    edges = squared_edges(ds)
    events = {}
    for i,c in enumerate(counts):
        if not c:
            continue
        a,b = edges[i:i+2]
        if mode=='label':
            a = b = Q(str(ds[i]))**2
        for j,r in enumerate(R):
            for side,d in enumerate((b,a)):
                events.setdefault(r*r*d**p,[]).append((side,j,c))
    lower = [0]*len(R)
    upper = lower[:]
    keys,lo,hi = [Q(0)],[tuple(lower)],[tuple(upper)]
    for key,changes in sorted(events.items()):
        for side,j,c in changes:
            (lower,upper)[side][j] += c
        keys.append(key)
        lo.append(tuple(lower))
        hi.append(tuple(upper))
    def norm(data):
        return tuple(tuple(Q(z,sum(counts)) for z in row) for row in data)
    return Curve(tuple(keys),norm(lo),norm(hi))


def states(A,B,l,u):
    """Enclose the states at any squared shift in [l,u]. None means infinity."""
    if not B:
        return list(zip(A.low,A.high,strict=True))
    if l<0 or (u is not None and (u<l or u<=0)):
        raise ValueError('invalid shift bounds')
    # At fixed cut, B's cumulative mass is smallest at u and largest at l.
    events = {}
    for k,keys,gain in [(0,A.start,1),(1,B.start,u),(2,B.start,l)]:
        if gain is None:
            continue
        for j,key in enumerate(keys):
            events.setdefault(key*gain,[]).append((k,j))
    i = [0,0,0]
    rows = []
    for key,changes in sorted(events.items()):
        for k,j in changes:
            i[k] = j
        a,b,c = i
        rows.append((A.low[a]+B.low[b],A.high[a]+B.high[c]))
    return rows


def replay(rows,target,coef,cap):
    """Lower bound valid for all laws on the supplied set of boxes."""
    norm = sum(map(abs,coef))
    if not norm:
        return Q(0)
    excess = sum(w*v for w,v in zip(coef,target,strict=True))
    top = max(sum(w*(u if w>0 else l) for w,l,u in zip(coef,low,high,strict=True))
              for low,high in rows)
    return max(Q(0),(excess-cap*max(0,top))/norm)


def optimize(rows,target,cap=CAP,attain=False):
    """SciPy supplies trial weights only. Recheck both directions as rationals."""
    import numpy as np
    from scipy.optimize import linprog
    lo,hi = [np.asarray(x,dtype=float) for x in zip(*rows)]
    y = np.asarray(target,dtype=float)
    n = len(y)
    mat = np.vstack([np.c_[hi,-lo,-np.ones(len(rows))],np.r_[np.ones(2*n),0.]])
    sol = linprog(np.r_[-y,y,float(cap)],mat,np.r_[np.zeros(len(rows)),1.],
                  bounds=(0,None),method='highs')
    if not sol.success:
        raise ArithmeticError(sol.message)
    coef = [round(float(v)*SCALE) for v in sol.x[:n]-sol.x[n:2*n]]
    floor = replay(rows,target,coef,cap)
    if not attain:
        return floor
    if any(lo!=hi for lo,hi in rows):
        raise ValueError('upper bound requires attainable states')
    weights = [max(0,round(-float(v)*SCALE)) for v in sol.ineqlin.marginals[:-1]]
    den = max(SCALE*cap,sum(weights))
    active = [(Q(cap*w,den),row[0]) for w,row in zip(weights,rows,strict=True) if w]
    bound = max(abs(y-sum(w*v[j] for w,v in active)) for j,y in enumerate(target))
    if not floor<=bound<=floor+TOL:
        raise ArithmeticError('loose trial '+str((float(floor),float(bound))))
    return floor,bound,len(active)


def cover(A,B,y,goal):
    """Entire open shift half-line via a finite closed cover in squared ratio."""
    def visit(l,u,depth):
        v = optimize(states(A,B,l,u),y)
        if v>=goal:
            yield l,u,v
            return
        if depth>=36:
            raise ArithmeticError(('unresolved shift',str(l),str(u),float(v)))
        mid = 2*l if u is None else (l+u)/2
        yield from visit(l,mid,depth+1)
        yield from visit(mid,u,depth+1)
    yield from visit(Q(0),Q(4),0)
    yield from visit(Q(4),None,0)


def outward(v,up=False):
    scale = 10**6
    n = -((-v*scale)//1) if up else (v*scale)//1
    return f'{n//scale}.{n%scale:06}'


def summarize(ds,a,b,blocks):
    outcomes,parts,checks = [],[],[]
    xa,xb = [tuple(mean(pair[i]) for pair in blocks[:6]) for i in (0,1)]
    y = xa+xb
    for p in (1,2):
        for mode in ('label','bands'):
            A,B = [build(ds,col,p,mode) for col in (a,b)]
            def report(scope,lo,hi=None,shift='',n=''):
                outcomes.append(dict(power=p,location=mode,scope=scope,
                      error_floor=outward(lo),error_cap=outward(hi,True) if hi is not None else '',
                      trial_B_factor=shift,active_states=n))

            for label,L,D,v in [('A',A,None,xa),('B',B,None,xb),('both',A,B,y)]:
                rows = states(L,D,Q(1),Q(1))
                if mode=='label':
                    low,high,n = optimize(rows,v,attain=True)
                    report(label,low,high,n=n)
                else:
                    report(label,optimize(rows,v))
            if mode=='label':
                # Exploratory candidate shifts. Only the complete cover
                # certifies that no other shift substantially improves these.
                shift = Q('.6821' if p==1 else '.6013')
                rows = states(A,B,shift**2,shift**2)
                _,high,n = optimize(rows,y,attain=True)
                goal = high-TOL
            else:
                goal = Q(0) if p==1 else Q('.13057')
                shift,high,n = positions(ds,a,b,p,y,blocks,checks)
            leaves = list(cover(A,B,y,goal))
            lo = min(v for l,u,v in leaves)
            if lo>high:
                raise ArithmeticError('inconsistent witnesses')
            report('shifted',lo,high,str(float(shift)),n)
            parts.extend(dict(power=p,location=mode,from_squared=str(l),
                              to_squared=str(u) if u is not None else 'inf',
                              error_floor=outward(v)) for l,u,v in leaves)
    return {OUTPUT:table(outcomes),LOG:table(parts),FIT:table(checks)}


def witness(edges,counts,p,g,levels,choices,interval=None):
    """Return the rational threshold basis for a fixed placement at all rates."""
    cuts = sorted({(t/(r*g))**2 for r in R for t in levels})
    basis = [[Q(0) for t in levels] for r in R]
    for j,c in enumerate(counts):
        if not c:
            continue
        a,b = edges[j]**p,edges[j+1]**p
        grid = [a]+[v for v in cuts if a<v<b]+[b]
        weights = choices.get(str(j),[1]+[0]*(len(grid)-2))
        if min(weights)<0 or sum(weights)<=0:
            raise ValueError('invalid within-channel allocation')
        for (s,t),w in zip(pairwise(grid),weights,strict=True):
            amt = Q(c*w,sum(counts)*sum(weights))
            mid = (s+t)/2  # diameter^(2p)
            if interval is not None and w:
                # With a different shift we may reposition this mass anywhere
                # inside its channel while preserving the threshold pattern.
                k = bisect_left(cuts,mid)
                if k:
                    interval[0] = max(interval[0],g*g*cuts[k-1]/b)
                if k<len(cuts):
                    interval[1] = min(interval[1],g*g*cuts[k]/a)
            for i,r in enumerate(R):
                for k,u in enumerate(levels):
                    if (r*g)**2*mid<u*u:
                        basis[i][k] += amt
    return basis


def exact_weights(basis,y):
    """Solve for the heights of a square, nonsingular staircase basis."""
    n = len(y)
    if any(len(row)!=n for row in basis):
        raise ValueError('need square matrix')
    a = [[*map(Q,row),Q(v)] for row,v in zip(basis,y,strict=True)]
    for i in range(n):
        j = next((j for j in range(i,n) if a[j][i]),None)
        if j is None:
            raise ArithmeticError('dependent columns')
        a[i],a[j] = a[j],a[i]
        a[i] = [v/a[i][i] for v in a[i]]
        for j in range(n):
            if i!=j and a[j][i]:
                a[j] = [v-a[j][i]*q for v,q in zip(a[j],a[i],strict=True)]
    return [row[-1] for row in a]


def positions(ds,a,b,p,y,blocks,checks):
    import json
    trial = json.loads(POSITIONS.read_text(),parse_float=Q)[str(p)]
    h = trial['shift']
    levels = trial['levels']
    if min([h]+levels)<=0:
        raise ValueError('invalid staircase')
    edges = squared_edges(ds)
    left,right = trial['choices']
    interval = [Q(0),Q(4)]
    basis = (witness(edges,a,p,Q(1),levels,left)+
             witness(edges,b,p,h,levels,right,interval))
    if p==1:
        heights = exact_weights(basis,y)
    else:
        den = max(CAP,sum(trial['heights']))
        heights = [Q(CAP)*w/den for w in trial['heights']]
    if min(heights)<0 or sum(heights)>CAP:
        raise ArithmeticError('outside physical box')
    error = max(abs(sum(v*w for v,w in zip(row,heights,strict=True))-z)
                for row,z in zip(basis,y,strict=True))
    if p==1 and error:
        raise ArithmeticError('residual in exact fit')
    # Shrink the open interval strictly at both ends, then check as fractions.
    scale = 10**9
    l,u = [isqrt(int(t*scale**2)) for t in interval]
    l,u = Q(l+1,scale),Q(u-1,scale)
    if not interval[0]<l*l<h*h<u*u<interval[1]:
        raise ArithmeticError('shift interval too small')
    record = dict(power=p,shift_low=f'{float(l):.9f}',shift_high=f'{float(u):.9f}',
                  min_height=min(heights),sum_heights=sum(heights))
    if p==1:
        for label,tests in groups(blocks):
            def valid(A,B):
                z = exact_weights(basis,tuple(A[:6])+tuple(B[:6]))
                return min(z)>=0 and sum(z)<=CAP
            record[label] = sum(valid(A,B) for A,B in tests)
    else:
        record.update(means='',pairs='',delete='')
    checks.append(record)
    return h,error,len(heights)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('workbook',type=Path)
    parser.add_argument('--write',action='store_true')
    args = parser.parse_args()
    for name,data in summarize(*read(args.workbook)[:4]).items():
        if args.write:
            name.write_text(data)
        elif name.read_text()!=data:
            raise SystemExit('stale '+name.name)
        print(name.name,len(data.splitlines())-1,'rows')
