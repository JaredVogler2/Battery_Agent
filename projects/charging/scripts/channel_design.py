"""C54–55. Fixed designs and continuous uncertainty in diffusion length."""
import argparse
import csv
from functools import lru_cache
import io
import json
from pathlib import Path

from uptake_ramp import (Q, ZERO, ONE, RESULTS, SLACK, box, check_pi, digits, fixed,
                         mixture, rounded, source, upper, vector)
from uptake_onset import sphere
from ramp_rounding import extremum, TOTAL

INPUT = Path(__file__).with_name('channel_trials.json')
OUTPUT = RESULTS/'channel_design.csv'
COMMON = INPUT.with_name('channel_common.json')
DETAIL = OUTPUT.with_name('channel_contrasts.csv')
H,W = Q('.001'),Q('.00001')


def channels(ds):
    """Geometric diameter midpoints. Continue the exterior log spacing."""
    d = list(map(lambda v:Q(str(v)),ds))
    if not 0<d[0] or any(a>=b for a,b in zip(d,d[1:])):
        raise ValueError('need increasing labels')
    boundaries = [d[0]**3/d[1],*(x*y for x,y in zip(d,d[1:])),d[-1]**3/d[-2]]
    return [(100/u,100/l) for l,u in zip(boundaries,boundaries[1:])]


def witness(ds,counts,trial):
    """One admissible point distribution used for upper bounds only."""
    masses = []
    for d,n,(lo,hi) in zip(ds,counts,channels(ds),strict=True):
        if n:
            if d==9.86:
                rate = Q(trial['interior_rate'])
            else:
                rate = hi if d<=3.55 or d>9.86 else lo
            share = Q(n,sum(counts))
            if not lo<=rate<=hi or abs(share*TOTAL-n)>1:
                raise ValueError('infeasible witness')
            masses.append((rate,share))
    return tuple(masses)


def times(trial,k):
    p,x,y = vector(trial['trial'])[:3]
    if not 0<p<x<y<1 or k not in (4,5):
        raise ValueError('bad design')
    return (ZERO,p,x,y,ONE)[-k:]


def ceiling(ds,counts,trial,k):
    m = mixture(witness(ds,counts,trial),W)
    fit = vector(trial['trial'])[3:]
    cap = max(max(map(abs,fixed(m,H,W,fit,t)[0])) for t in times(trial,k))+SLACK
    if k==5:
        return cap/2,upper(m,H,W,fit,cap)
    edges = vector(trial['bins'])
    fits = [fit]+[vector(v) for v in trial['rivals']]
    if (len(edges)!=6 or len(fits)!=5 or edges[0] or edges[-1]!=1
            or any(u<=l for l,u in zip(edges,edges[1:]))):
        raise ValueError('invalid omission cover')
    leaves = 0
    for i,params in enumerate(fits):
        if i:
            leaves += upper(m,H,W,params,cap,right=edges[i])
        if i<4:
            leaves += upper(m,H,W,params,cap,left=edges[i+1])
    return cap/2,leaves


def quadratic(l,u,c):
    """Minimum linear interpolant minus c*x*(1-x) over [0,1]."""
    if c<0:
        raise ArithmeticError('negative curvature allowance')
    diff = abs(l-u)
    return min(l,u) if diff>=c else min(l,u)-(c-diff)**2/(4*c)


def box_floor(point,a,b,l,u,singular=ZERO):
    """A lower bound on one signed sum over a rate and age rectangle."""
    A,B,C,D = point(a,l),point(b,l),point(a,u),point(b,u)
    # Point results include lower/upper values and upper/lower weighted
    # derivatives for the absolute values of the negative coefficients.
    r0 = (b-a)*(A[2]-B[3])
    r1 = (b-a)*(C[2]-D[3])
    # At the origin bound a negative singular term by its full variation.
    if singular and not l:
        age = (u-l)*(b/a)**2*A[4]
        extra = singular*sphere(b*u)[0][1]
    else:
        age = (u-l)*(b/a)**2*(A[4]-C[5])
        extra = ZERO
    low = quadratic(quadratic(A[0],B[0],r0),quadratic(C[0],D[0],r1),age)
    return low-extra,min(A[1],B[1],C[1],D[1]),max(r0,r1),age+extra


@lru_cache(maxsize=12000)
def step(t,r):
    value,d = sphere(t*r)
    if not t:
        # The time derivative here is unused, see the singular case above.
        return value,(ZERO,ZERO),(ZERO,ZERO)
    return value,tuple(v*r for v in d),tuple(v*t for v in d)


def prove(ts,weights,a,b,tol=None,free=False):
    """Bound the minimum. Without tol require a nonnegative sign everywhere."""
    if not 0<a<=b or len(ts)!=len(weights) or sum(weights) or not any(weights):
        raise ValueError('invalid contrast')

    singular = max(ZERO,-weights[0]) if free and not ts[0] else ZERO

    @lru_cache(maxsize=None)
    def point(r,s):
        val = [ZERO]*6
        for t,z in zip(ts,weights):
            if z==0:
                continue
            (g,G),(d,D),(e,E) = step(t+s,r) if free else box(t+s,r,W)
            if z>0:
                val[0] += z*g
                val[1] += z*G
            else:
                val[0] += z*G
                val[1] += z*g
                val[2] -= z*E
                val[3] -= z*e
                val[4] -= z*D
                val[5] -= z*d
        return tuple(val)

    best = ONE
    def visit(x,y,l,u,depth):
        nonlocal best
        low,high,rate,age = box_floor(point,x,y,l,u,singular)
        best = min(best,high)
        target = ZERO if tol is None else best-tol
        if low>=target:
            return low,1
        if depth>65 or (tol is None and high<0):
            raise ArithmeticError(('contrast',float(x),float(y),float(l),float(u),float(low)))
        if rate>age:
            mid = (x+y)/2
            left = x,mid,l,u
            right = mid,y,l,u
        else:
            mid = (l+u)/2
            left = x,y,l,mid
            right = x,y,mid,u
        v,n = visit(*right,depth+1)
        z,m = visit(*left,depth+1)
        return min(v,z),n+m

    low,n = visit(a,b,ZERO,H+W if free else H,0)
    point.cache_clear()
    return rounded(low,low)[0],n


def contrasts(trial,k,free=False):
    ts = times(trial,k)
    edges = vector(trial['edges'])
    rows = trial['dual']
    if (len(rows)!=len(edges)+1 or not edges or
            any(x>=y for x,y in zip(edges,edges[1:]))):
        raise ValueError('invalid cover')
    for j,row in enumerate(rows):
        if len(row)!=k or any(type(z)!=int for z in row) or sum(row) or not any(row):
            raise ValueError('invalid contrast')
        if j in (0,len(edges)):
            # At the low-rate boundary require -,+,-. At high rates +,-,+.
            signs = [1 if z>0 else -1 for z in row if z]
            if signs!=([-1,1,-1] if j==0 else [1,-1,1]):
                raise ValueError('invalid tail')
        scale = sum(map(abs,row))
        weights = tuple(Q(z,scale) for z in row)
        a,b = edges[max(0,j-1)],edges[min(j,len(edges)-1)]
        _,n = prove(ts,tuple(-z for z in weights),a,b,free=free)
        yield j,ts,weights,n


def floors(ds,counts,trial,k,free=False):
    bounds = channels(ds)
    for j,ts,weights,n in contrasts(trial,k,free):
        values = []
        parts = 0
        for (a,b),c in zip(bounds,counts,strict=True):
            tol = Q('0.000002') if j in (3,4) else Q('.00004')
            if not c:
                tol = Q('.001')
            value,branches = prove(ts,weights,a,b,tol,free)
            values.append(value)
            parts += branches
        fixed_share = sum(v*c for v,c in zip(values,counts))/sum(counts)
        uncertain = extremum(values,counts,False,False)
        yield j,fixed_share/2,uncertain/2,n,parts


def render(path):
    check_pi()
    ds,*cols = source(path)
    summary,detail = io.StringIO(),io.StringIO()
    rows = csv.writer(summary,lineterminator='\n')
    log = csv.writer(detail,lineterminator='\n')
    rows.writerow('sample forcing count fixed_share_lower rounded_share_lower '
                  'four_upper full_upper cap_parts'.split())
    log.writerow('sample forcing count band fixed_share_lower rounded_share_lower '
                 'rival_parts channel_parts'.split())

    def assess(name,col,label,trial,k,free):
        data = list(floors(ds,col,trial,k,free))
        for j,a,b,n,m in data:
            log.writerow([name,label,k,j,digits(a),digits(b),n,m])
        return min(v[1] for v in data),min(v[2] for v in data)

    common = json.loads(COMMON.read_text())
    shared = []
    for name,col,row in zip('AB',cols,json.loads(INPUT.read_text()),strict=True):
        if row['sample']!=name or len(row['designs'])!=2:
            raise ValueError('bad trial labels')
        four,five = row['designs']
        cap4,m = ceiling(ds,col,four,4)
        full,n = ceiling(ds,col,five,5)
        for k,trial in enumerate((four,five),4):
            fixed_share,uncertain = assess(name,col,'linear',trial,k,False)
            if not (0<uncertain<=fixed_share<=full and
                    (fixed_share<=cap4 if k==4 else uncertain>cap4)):
                raise ArithmeticError('invalid or inconclusive comparison')
            rows.writerow([name,'linear',k,digits(fixed_share),digits(uncertain),
                           digits(cap4,True),digits(full,True),m if k==4 else n])
        if times(common[0],5)!=times(common[1],5):
            raise ValueError('inconsistent common design')
        a,b = assess(name,col,'unknown',common[int(name=='B')],5,True)
        if b<=cap4:
            raise ArithmeticError('no robust gain')
        rows.writerow([name,'unknown',5,digits(a),digits(b),digits(cap4,True),digits(full,True),''])
        if name=='A':
            a,b = assess(name,col,'unknown_B_weights',common[1],5,True)
        shared.append((a,b,cap4,full))
    a,b,f,u = map(min,zip(*shared))
    if b<=f:
        raise ArithmeticError('no blend gain')
    rows.writerow(['blend','unknown',5,digits(a),digits(b),digits(f,True),digits(u,True),''])
    return {OUTPUT:summary.getvalue(),DETAIL:detail.getvalue()}


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('workbook',type=Path)
    parser.add_argument('--write',action='store_true')
    args = parser.parse_args()
    for target,data in render(args.workbook).items():
        if args.write:
            target.write_text(data)
        elif target.read_text()!=data:
            raise SystemExit(f'output differs from {target}')
        print(target.name,len(data.splitlines())-1,'rows')
