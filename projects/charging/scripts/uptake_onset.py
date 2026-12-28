"""C47-C48. Unknown step age in spherical uptake, with free gain and offset."""
import csv
from decimal import Decimal as D, localcontext
from fractions import Fraction as Q
from functools import lru_cache
import io
from math import isqrt
from pathlib import Path
import sys

from uptake_delay import LABELS, OUTPUT as DELAY, P, PLO, PHI, SEEDS, as_decimal
from uptake_horizon import check_pi, solve, unit
from uptake_amplitude import slope
from uptake_delay import bounds, fit, model

OUTPUT = Path(__file__).resolve().parents[1]/'results/uptake_onset.csv'
AGES = tuple(map(D, ('1e-8','1e-7','1e-6','1e-5','5e-5','1e-4','2e-4','5e-4','1e-3')))
Z, O = D(0), D(1)


def proposal(label,h):
    """Candidate four contacts. Decimal solves only propose, never certify."""
    a,b = map(as_decimal,SEEDS[label][:2])
    with DELAY.open() as stream:
        base = next(row for row in csv.DictReader(stream) if row['match']==label
                    and row['start']=='0' and row['finish']=='1')
    x,y,r,g = [D(base[k]) for k in ('time_1','time_2','rate','gain')]
    mu = (1/a.sqrt()+1/b.sqrt())/2
    p = g*g*r*h/(mu**2-g*g*r)

    def data(t):
        u,v,w = model((t+h)*P/a),model((t+h)*P/b),model(t*P*r)
        mix = [(u[k]/a**k+v[k]/b**k)*P**k/2 for k in (1,2)]
        return ((u[0]+v[0])/2-g*w[0],mix[0]-g*P*r*w[1],mix[1]-g*(P*r)**2*w[2],
                w[0],P*w[1],P*P*w[2],mix[0])

    for _ in range(50):
        A,B,C,H = map(data,(p,x,y,O))
        rows = [[A[1],Z,-C[1],g*(y*C[4]-p*A[4]),C[3]-A[3],C[0]-A[0]],
                [Z,B[1],Z,g*(H[4]-x*B[4]),H[3]-B[3],H[0]-B[0]]]
        for j,(t,d) in enumerate(zip((p,x,y),(A,B,C))):
            rows.append([d[2] if i==j else Z for i in range(3)]+
                        [-g*(d[4]+r*t*d[5]),-r*d[4],-d[1]])
        step = solve(rows)
        if max(map(abs,step))<D('1e-26'):
            o = (A[0]+H[0])/2
            # Slopes of an affine family for the lower bound at earlier ages.
            scale = D('.20')
            deriv = solve([[O,d[3],t*g*d[4],d[6]+sign*scale]
                           for t,d,sign in ((x,B,1),(y,C,-1),(O,H,1))])
            return (p,x,y,r,g,o,*deriv)
        factor = O
        while factor>D('1e-12'):
            trial = [v+factor*w for v,w in zip((p,x,y,r,g),step)]
            if Z<trial[0]<trial[1]<trial[2]<O and min(trial[3:])>0:
                break
            factor /= 2
        else:
            break
        p,x,y,r,g = trial
    raise ArithmeticError(('no trial',label,h))


# The checker receives rational trial values only.
DEN = 10**24
EPS = Q(1,10**11)


def rounded(lo,hi):
    return Q(lo*DEN//1,DEN),Q(-((-hi*DEN)//1),DEN)


def root(q):
    n = isqrt(q.numerator*DEN**2//q.denominator)
    return Q(n,DEN),Q(n+1,DEN)


@lru_cache(maxsize=32000)
def sphere(t):
    """Return enclosures for F(t), F'(t) for unit diffusion time."""
    if t<0 or not isinstance(t,Q):
        raise ValueError('expected nonnegative rational')
    if not t:
        return (Q(0),Q(0)),None
    if t<=Q(1,64):
        # Poisson form. Sum_{n>=1} exp(-n²/t) < 2^-90 for t<=1/64.
        lo = root(t/root(PHI)[1])[0]
        hi = root(t/root(PLO)[0])[1]*(1+Q(2,2**90))
        return rounded(6*lo-3*t,6*hi-3*t),rounded(3*lo/t-3,3*hi/t-3)
    f = rounded(unit(PLO*t)[0],unit(PHI*t)[1])
    df = rounded(6*slope(PHI*t)[0],6*slope(PLO*t)[1])
    return f,df


def mixture(label,t):
    a,b = SEEDS[label][:2]
    u,v = sphere(t/a),sphere(t/b)
    result = tuple((i+j)/2 for i,j in zip(u[0],v[0]))
    slopes = tuple((i/a+j/b)/2 for i,j in zip(u[1],v[1])) if t else None
    return result,slopes


def fixed(label,t,h,r,g,o,age=Q(0)):
    (l,u),m = mixture(label,t+h)
    (a,b),f = sphere((t+age)*r)
    return (l-o-g*b,u-o-g*a),m,tuple(g*r*v for v in f) if f else None


def across_ages(label,t,h,r,g,deriv,sign):
    """Verify sign * residual decreases as the reference age grows."""
    do,dg,dr = deriv
    if not (dr<0 and dg<0 and min(t,g,r,h)>0 and sign in (-1,1)):
        raise ValueError('invalid witness')
    def visit(l,u,depth):
        if depth>20:
            raise ArithmeticError('age derivative not certified')
        rl,rh = r+dr*(u-h),r+dr*(l-h)
        gl,gh = g+dg*(u-h),g+dg*(l-h)
        (f0,_),(_,fp0) = sphere(t*rl)
        (_,f1),(fp1,_) = sphere(t*rh)
        low = mixture(label,t+u)[1][0]-do-dg*f0-gl*dr*t*fp1
        high = mixture(label,t+l)[1][1]-do-dg*f1-gh*dr*t*fp0
        if max(sign*low,sign*high)<0:
            return 1
        mid = (l+u)/2
        return visit(l,mid,depth+1)+visit(mid,u,depth+1)
    return visit(Q(0),h,0)


def whole(label,h,r,g,o,points,cap,age=Q(0),start=Q(0)):
    """Branch on time only. Bound an entire interval from monotone slopes."""
    def value(t):
        return fixed(label,t,h,r,g,o,age)
    def visit(l,u,L,U,depth):
        if depth>65 or max(-L[0][0],L[0][1],-U[0][0],U[0][1])>cap:
            raise ArithmeticError(('cap too small',label,float(h),float(l),float(u)))
        # At zero the singleton slope is infinite. The upper bound on R'
        # remains finite and uses the slope at the right endpoint.
        upper = L[1][1]-U[2][0]
        if upper<=0 or (l and U[1][0]>=L[2][1]):
            return 1
        if max(L[0][1],-U[0][0])+upper*(u-l)<=cap:
            return 1
        mid = (l+u)/2
        M = value(mid)
        return visit(l,mid,L,M,depth+1)+visit(mid,u,M,U,depth+1)
    return sum(visit(l,u,value(l),value(u),0) for l,u in zip((start,)+points,points))


def certify(label,h,params):
    if not all(isinstance(x,Q) for x in (h,*params)):
        raise TypeError('expected fractions')
    p,x,y,r,g,o,*deriv = params
    if not 0<p<x<y<1 or min(h,r,g)<=0:
        raise ValueError('invalid times or fit')
    points = (p,x,y,Q(1))
    low = Q(1)
    count = 0
    for t,sign in zip(points,(-1,1,-1,1)):
        count += across_ages(label,t,h,r,g,deriv,sign)
        error = fixed(label,t,h,r,g,o)[0]
        low = min(low,*(sign*v for v in error))
    if low<=0:
        raise ArithmeticError('no alternating lower bound')
    leaves = whole(label,h,r,g,o,points,low+2*EPS)
    return low/2,low/2+EPS,count,leaves


def search(label,target,known):
    """Propose a bracket. Only the bounds at both endpoints will be used."""
    lo,hi = D('1e-9'),D('0.01') if known else D('0.0001')
    with DELAY.open() as stream:
        base = next(row for row in csv.DictReader(stream) if row['match']==label
                    and row['start']=='0' and row['finish']=='1')
    seed = tuple(D(base[k]) for k in ('z1','z2','rate','gain'))
    a,b = map(as_decimal,SEEDS[label][:2])
    while hi-lo>D('1e-11'):
        h = (hi+lo)/2
        if known:
            _,_,r,g,o = fit(label,h,O,seed)
            u = Z
        else:
            _,_,_,r,g,o,*_ = proposal(label,h)
            u = h
        e = ((model(P*(1+u)/a)[0]+model(P*(1+u)/b)[0])/2-g*model(r*P)[0]-o)/2
        if e>target:
            lo = h
        else:
            hi = h
    return (lo-D('1e-10'),hi+D('1e-10')),seed


def record(label,h,kind='window',target='',seed=None):
    if seed:
        args = tuple(Q(round(z,21)) for z in fit(label,h,O,seed))
        l,u = bounds(label,Q(h),Q(1),*args)
        x,y,r,g,o = map(as_decimal,args)
        coords = (h,round(x/P,16),round(y/P,16),r,g,o,'','','')
        count = leaves = ''
    else:
        coords = tuple(round(z,21) for z in proposal(label,h))
        l,u,count,leaves = certify(label,Q(h),tuple(map(Q,coords)))
    floor,ceil = D(l*10**13//1)/10**13,D(-((-u*10**13)//1))/10**13
    if target and not (floor>target if kind.endswith('pass') else ceil<target):
        raise ArithmeticError(('unproved threshold',label,h,kind,floor,ceil))
    keys = 'first second third rate gain offset offset_slope gain_slope rate_slope'.split()
    return dict(match=label,kind=kind,target=target,h=h,**dict(zip(keys,coords)),
                age_parts=count,time_parts=leaves,tolerance_lower=floor,tolerance_upper=ceil)


def rows():
    check_pi()
    with localcontext() as ctx:
        ctx.prec=42
        out=[]
        for label,target in zip(LABELS,(D('.006'),D('.02'))):
            for h in AGES:
                if h<=D('.0001') or label=='mean_length':
                    out.append(record(label,h))
            for known in (False,True):
                bracket,seed = search(label,target,known)
                for h,side in zip(bracket,('pass','fail')):
                    out.append(record(label,h,('known_' if known else 'unknown_')+side,
                                      target,seed if known else None))
    return out


def run(write=False):
    data = rows()
    stream = io.StringIO()
    writer = csv.DictWriter(stream,fieldnames=list(data[0]),lineterminator='\n')
    writer.writeheader()
    writer.writerows(data)
    raw = stream.getvalue().encode()
    if write:
        OUTPUT.write_bytes(raw)
    elif OUTPUT.read_bytes()!=raw:
        raise ValueError('onset certificates changed')
    print(f'Checked {len(data)} uptake cases with uncertain or known onset.')


if __name__=='__main__':
    if sys.argv[1:] not in ([],['--write']):
        raise SystemExit('usage: uptake_onset.py [--write]')
    run(bool(sys.argv[1:]))
