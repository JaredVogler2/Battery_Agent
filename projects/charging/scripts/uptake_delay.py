"""C46. Spherical uptake discrimination on a delayed observation window."""
import csv
from decimal import Decimal as D, localcontext
from fractions import Fraction as Q
from functools import lru_cache
import io
from pathlib import Path
import sys

from uptake_horizon import (CONTACTS, P, PLO, PHI, SEEDS, as_decimal, check_pi,
                            derivative, jet, shape, solve, unit)

OUTPUT = Path(__file__).resolve().parents[1]/'results/uptake_delay.csv'
LABELS = ('mean_time','mean_length')
STARTS = tuple(map(D,('0','.00001','.00005','.0001','.000125','.000135',
                      '.00014','.00025','.0005','.001','.0025','.005','.01',
                      '.025','.05','.075','.1')))
FINISHES = (None,D(2),D(1),D('.5'))
ZERO, ONE = D(0),D(1)


@lru_cache(maxsize=8000)
def model(z):
    """Decimal proposals only. The verifier uses the full eigenfunction series."""
    if z is None:
        return ONE,ZERO,ZERO
    if not z:
        return ZERO,ZERO,ZERO
    if z<D('.05'):
        h = (P.sqrt()*z).sqrt()
        return (6*h-3*z)/P, (3*h/z-3)/P, -3*h/(2*P*z*z)
    return shape(z)


def fit(label,start,finish,seed):
    """Solve for two stationary points, rate and gain. None denotes infinity."""
    a,b = map(as_decimal,SEEDS[label][:2])
    l,h = start*P,finish*P if finish else None
    x,y,r,g = seed[:4]
    for _ in range(35):
        def data(z):
            if z is None:
                return ONE-g,ZERO,ZERO,ONE,ZERO,ZERO
            u,v,w = model(z/a),model(z/b),model(r*z)
            return (*((u[k]/a**k+v[k]/b**k)/2-g*w[k]*r**k for k in range(3)),*w)
        L,X,Y,H = map(data,(l,x,y,h))
        # For the unshifted error, equal levels at L,Y and X,H.
        dx,dy,dr,dg = solve([
            [ZERO,Y[1],g*(l*L[4]-y*Y[4]),L[3]-Y[3],L[0]-Y[0]],
            [X[1],ZERO,g*((h or ZERO)*H[4]-x*X[4]),H[3]-X[3],H[0]-X[0]],
            [X[2],ZERO,-g*(X[4]+x*r*X[5]),-r*X[4],-X[1]],
            [ZERO,Y[2],-g*(Y[4]+y*r*Y[5]),-r*Y[4],-Y[1]]])
        if max(map(abs,(dx,dy,dr,dg)))<D('1e-24'):
            return x,y,r,g,(L[0]+H[0])/2
        f = ONE
        while f>D('1e-12'):
            if (l<x+f*dx<y+f*dy and (h is None or y+f*dy<h)
                    and min(r+f*dr,g+f*dg)>0):
                break
            f /= 2
        else:
            break
        x,y,r,g = x+f*dx,y+f*dy,r+f*dr,g+f*dg
    raise ArithmeticError(('nonconvergence',label,start,finish))


def bounds(label,start,finish,x,y,r,g,o):
    """Rational lower and upper bounds for epsilon*. Times x,y are in z units."""
    if not all(isinstance(v,Q) for v in (start,x,y,r,g,o)) or (
            finish is not None and not isinstance(finish,Q)):
        raise TypeError('expected fractions')
    a,b = SEEDS[label][:2]
    w = Q(1,10**9)
    if (not 0<=PHI*start<x*(1-w) or not x*(1+w)<y*(1-w)
            or (finish is not None and not y*(1+w)<PLO*finish) or min(r,g)<=0):
        raise ValueError('invalid window or contacts')

    def err(l,h):
        return ((unit(l/a)[0]+unit(l/b)[0])/2-g*unit(r*h)[1]-o,
                (unit(h/a)[1]+unit(h/b)[1])/2-g*unit(r*l)[0]-o)

    L = err(PLO*start,PHI*start) if start else (-o,-o)
    H = err(PLO*finish,PHI*finish) if finish else (1-g-o,1-g-o)
    low,high = min(-L[1],H[0]),max(-L[0],H[1])
    for z,sign in ((x,1),(y,-1)):
        l,h = z*(1-w),z*(1+w)
        if (min(sign*t for t in derivative(a,b,r,g,l))<=0 or
                max(sign*t for t in derivative(a,b,r,g,h))>=0):
            raise ArithmeticError('unverified critical point')
        e = err(z,z)
        slope = max(map(abs,derivative(a,b,r,g,z)))
        move = z*w*slope+(1+g)*(z*w)**2/(2*l*l)
        low = min(low,min(sign*t for t in e))
        high = max(high,max(map(abs,e))+move)
    if not 0<low<=high:
        raise ArithmeticError('alternation failed')
    return low/2,high/2


def record(label,s,t,fit,kind='window',target=''):
    x,y,r,g,o = [round(v,24) for v in fit]
    lo,hi = bounds(label,Q(s),Q(t) if t else None,*map(Q,(x,y,r,g,o)))
    scale = 10**20
    low,high = D(lo*scale//1)/scale,D(-((-hi*scale)//1))/scale
    if not 0<low<=high<low+D('2e-18'):
        raise ArithmeticError('loose bracket')
    a,b = map(as_decimal,SEEDS[label][:2])
    return dict(match=label,a=a,b=b,kind=kind,target=target,start=s,finish=t if t else 'infinity',
                z1=x,z2=y,time_1=round(x/P,12),time_2=round(y/P,12),rate=r,gain=g,offset=o,
                tolerance_lower=low,tolerance_upper=high)


def windows(label):
    x,y,r,d = map(D,CONTACTS[label,1].split())
    base = x,y,r,1-2*d
    cache = {}
    for s in STARTS:
        base = seed = fit(label,s,None,base)
        for t in FINISHES:
            if t:
                seed = fit(label,s,t,seed)
            cache[s,t] = seed
    for i in range(11,51):
        s = D(i)/100
        x,y,r,g,_ = base
        base = fit(label,s,None,(x+P/100,y+P/100,r,g))
        if i in (15,20,30,40,50):
            cache[s,None] = base
    return cache


def proposal(left,right,guess,estimate,positive,width):
    """Bisection of a trial margin. Only the final rational checks are evidence."""
    while right-left>width:
        t = (left+right)/2
        guess = estimate(t,guess)
        if positive(guess):
            left = t
        else:
            right = t
    return left,right,guess


def tolerance(fit):
    # The shifted error at the first interior point is +2*epsilon.
    # This expression is only needed for the end at infinity.
    return (1-fit[3]-fit[4])/2


def delay_crossing(label,target,l,h,cache):
    def estimate(s,guess):
        return fit(label,s,None,guess)
    a,b,seed = proposal(l,h,cache[l,None],estimate,
                        lambda u:tolerance(u)>target,D('1e-14'))
    center = round((a+b)/2,13)
    rows = []
    for k in (-1,1):
        s = center+k*D('1e-13')
        rows.append(record(label,s,None,estimate(s,seed),'last_start',target))
    if not rows[0]['tolerance_lower']>target>rows[1]['tolerance_upper']:
        raise ArithmeticError('delay crossing failed')
    return center,rows


def terminal_crossing(label,s,target,seed):
    def estimate(t,guess):
        return fit(label,s,t,guess)
    def below(u):
        x,y,r,g,o = u
        a,b = map(as_decimal,SEEDS[label][:2])
        error = (model(x/a)[0]+model(x/b)[0])/2-g*model(x*r)[0]-o
        return error<2*target
    l,h,seed = proposal(D('.5'),D(8),seed,estimate,below,D('1e-10'))
    center = round((l+h)/2,9)
    rows = []
    for k in (-1,1):
        t = center+k*D('1e-9')
        rows.append(record(label,s,t,estimate(t,seed),'terminal',target))
    if not rows[0]['tolerance_upper']<target<rows[1]['tolerance_lower']:
        raise ArithmeticError('terminal crossing failed')
    return rows


def reversal(caches):
    def estimate(s,guess):
        return [fit(label,s,None,u) for label,u in zip(LABELS,guess)]
    l = D('.05')
    seeds = [caches[label][l,None] for label in LABELS]
    positive = lambda v:tolerance(v[0])<tolerance(v[1])
    l,h,seed = proposal(l,D('.075'),seeds,estimate,positive,D('1e-11'))
    center = round((l+h)/2,10)
    for k in (-1,1):
        s = center+k*D('1e-10')
        rows = [record(label,s,None,u,'reversal')
                for label,u in zip(LABELS,estimate(s,seed))]
        a,b = rows if k<0 else rows[::-1]
        if a['tolerance_upper']>=b['tolerance_lower']:
            raise ArithmeticError('ordering not verified')
        yield from rows


def results():
    check_pi()
    model.cache_clear()
    with localcontext() as ctx:
        ctx.prec = 50
        caches = {}
        for label in LABELS:
            cache = caches[label] = windows(label)
            for (s,t),u in cache.items():
                yield record(label,s,t,u)
        yield from reversal(caches)
        for label,target,l,h in ((LABELS[0],'.005','.01','.025'),
                                 (LABELS[1],'.01','.01','.025')):
            _,rows = delay_crossing(label,D(target),D(l),D(h),caches[label])
            yield from rows
        label,target = LABELS[1],D('.02')
        cache = caches[label]
        limit,rows = delay_crossing(label,target,D('.000135'),D('.00014'),cache)
        yield from rows
        for s in STARTS[:6]+tuple(limit-D(10)**(-k) for k in range(7,11)):
            yield from terminal_crossing(label,s,target,cache[D('.0001'),None])
    model.cache_clear()
    jet.cache_clear()


def run(write=False):
    rows = list(results())
    buf = io.StringIO()
    out = csv.DictWriter(buf,fieldnames=rows[0],lineterminator='\n')
    out.writeheader()
    out.writerows(rows)
    if write:
        OUTPUT.write_text(buf.getvalue())
    elif OUTPUT.read_text()!=buf.getvalue():
        raise ValueError('stale C46 result')
    print('Verified',len(rows),'delayed uptake bounds including infinite horizons.')


if __name__=='__main__':
    run('--write' in sys.argv)
