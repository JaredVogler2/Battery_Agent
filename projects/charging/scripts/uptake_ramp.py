"""C51–C52. Exact checks of finite-rise spherical uptake designs."""
import argparse
import csv
from functools import lru_cache
import io
import json
from pathlib import Path

from channel_order import source
from diffusivity_order import SCALE, exponential
from uptake_onset import Q, root, rounded, check_pi, PLO, PHI

TRIALS = Path(__file__).with_name('ramp_trials.json')
RESULTS = TRIALS.parents[1]/'results'
PAIR = ((Q(2),Q(1,2)),(Q(2,3),Q(1,2)))
ZERO, ONE = Q(0), Q(1)
UNIT = 10**10
SLACK = Q(20,UNIT)
PI_LO, PI_HI = root(PLO)[0],root(PHI)[1]


@lru_cache(maxsize=24000)
def primitive(t):
    """Enclose the sphere step response and its integral from zero."""
    if not isinstance(t,Q) or t<0:
        raise ValueError('nonnegative rational required')
    if not t:
        return (ZERO,ZERO),(ZERO,ZERO)
    if t<=Q(1,64):
        lo = root(t/PI_HI)[0]
        hi = root(t/PI_LO)[1]*(1+Q(2,2**90))
        return (rounded(6*lo-3*t,6*hi-3*t),
                rounded(4*t*lo-3*t*t/2,4*t*hi-3*t*t/2))
    q,Qhi = exponential(PHI*t)[0],exponential(PLO*t)[1]
    x = X = SCALE
    y,Y = q,Qhi
    n = a = b = c = d = 0
    while X > SCALE >> 84:
        n += 1
        x = x*y//SCALE
        X = (X*Y+SCALE-1)//SCALE
        y = y*q*q//(SCALE*SCALE)
        Y = (Y*Qhi*Qhi+SCALE*SCALE-1)//(SCALE*SCALE)
        a += x//(n*n)
        b += (X+n*n-1)//(n*n)
        c += x//(n**4)
        d += (X+n**4-1)//(n**4)
    base = t-Q(1,15)
    return (rounded(1-Q(6*(b+X),SCALE)/PLO,1-Q(6*a,SCALE)/PHI),
            rounded(base+Q(6*c,SCALE)/PHI**2,base+Q(6*(d+X),SCALE)/PLO**2))


@lru_cache(maxsize=16000)
def box(t,r,w):
    """Value, time derivative, rate derivative."""
    if not all(isinstance(x,Q) for x in (t,r,w)) or t<0 or min(r,w)<=0:
        raise ValueError('invalid ramp')
    (l,L),(a,A) = primitive(t*r)
    (u,U),(c,C) = primitive((t+w)*r)
    g,G = rounded((c-A)/(w*r),(C-a)/(w*r))
    return ((g,G),rounded((u-L)/w,(U-l)/w),
            rounded(((t+w)*u-t*L-w*G)/(w*r),((t+w)*U-t*l-w*g)/(w*r)))


def mixture(model,w):
    if (sum(c for r,c in model)!=1 or
            any(min(r,c)<=0 or not isinstance(r,Q) or not isinstance(c,Q) for r,c in model)):
        raise ValueError('invalid point masses')

    @lru_cache(maxsize=8000)
    def at(t):
        terms = [(c,box(t,r,w)) for r,c in model]
        return tuple(rounded(*(sum(c*d[k][i] for c,d in terms) for i in range(2)))
                     for k in range(2))
    return at


def fixed(m,h,w,trial,t):
    o,g,r,b = trial
    if min(g,r)<=0 or not 0<=b<=h:
        raise ValueError('invalid competitor')
    (lo,hi),slope = m(t+h)
    (f,F),(v,V),_ = box(t+b,r,w)
    return (lo-o-g*F,hi-o-g*f),slope,(g*v,g*V)


def across(m,h,w,end,trial,deriv,t,sign,start):
    """Prove sign*dR/ds < 0 on the entire affine segment."""
    o,g,r,b = trial
    do,dg,dr,db = deriv
    if not (0<=start<end<=h and dr<0 and dg<0 and db>=0 and
            0<=b+db*(start-end)<=b<=h and min(g,r)>0):
        raise ValueError('invalid segment')

    def visit(l,u,depth):
        gl,gu = g+dg*(u-end),g+dg*(l-end)
        rl,ru = r+dr*(u-end),r+dr*(l-end)
        vl,vu = t+b+db*(l-end),t+b+db*(u-end)
        (a,_),(_,D),(_,E) = box(vl,rl,w)
        (_,A),(d,dhi),(e,_) = box(vu,ru,w)
        # Pointwise monotonicity of F' bounds all arguments in the box.
        low = (m(t+u)[1][0]-do-dg*a-gu*db*ru*D/rl
               -gl*dr*max(0,e-(vu-vl)*dhi/ru))
        high = (m(t+l)[1][1]-do-dg*A-gl*db*rl*d/ru
                -gu*dr*(E+(vu-vl)*D/rl))
        if (high if sign>0 else -low)<0:
            return 1
        if depth>22:
            raise ArithmeticError(('age derivative',float(t),float(l),float(u)))
        mid = (l+u)/2
        return visit(l,mid,depth+1)+visit(mid,u,depth+1)
    return visit(start,end,0)


def vector(line):
    return tuple(map(Q,line.split()))


def lower(m,h,w,certificate,five):
    p,x,y,*trial = vector(certificate[0])
    b = trial[3]
    if not (0<=p<x<y<1 and ((five and b>0 and p>0) or (not five and b==0))
            and len(certificate)==2+int(five)):
        raise ValueError('invalid contacts or age')
    times = (p,x,y,ONE)
    if five:
        times = (ZERO,)+times
    signs = (1,-1,1,-1,1)[-len(times):]
    floor = min(min(z*v for v in fixed(m,h,w,trial,t)[0]) for z,t in zip(signs,times))
    if floor<=0:
        raise ArithmeticError('missing alternation')
    end,parts = h,0
    for line in certificate[1:]:
        deriv = vector(line)
        if trial[3]:
            if deriv[3]<=0:
                raise ValueError('missing hinge')
            start = end-trial[3]/deriv[3]
        else:
            start = ZERO
        for z,t in zip(signs,times):
            parts += across(m,h,w,end,trial,deriv,t,z,start)
        trial = tuple(v+d*(start-end) for v,d in zip(trial,deriv))
        end = start
        times,signs = times[-4:],signs[-4:]
    if end or trial[3]:
        raise ValueError('incomplete age coverage')
    return floor,parts


def upper(m,h,w,trial,cap,left=ZERO,right=ONE):
    """Cover a closed clock interval with monotone slopes or slope bounds."""
    def value(t):
        return fixed(m,h,w,trial,t)

    def visit(l,u,L,U,depth):
        err = max(-L[0][0],L[0][1],-U[0][0],U[0][1])
        if depth>65 or err>cap:
            raise ArithmeticError(('upper',float(l),float(u),float(err-cap)))
        high = L[1][1]-U[2][0]
        if high<=0 or U[1][0]>=L[2][1] or max(L[0][1],-U[0][0])+high*(u-l)<=cap:
            return 1
        mid = (l+u)/2
        M = value(mid)
        return visit(l,mid,L,M,depth+1)+visit(mid,u,M,U,depth+1)
    return visit(left,right,value(left),value(right),0)


def digits(x,up=False):
    k = -((-x*UNIT)//1) if up else (x*UNIT)//1
    return f'{k//UNIT}.{k%UNIT:010}'


def certify(case,model):
    h,w = Q(case['h']),Q(case['w'])
    m = mixture(model,w)
    lo,branches = lower(m,h,w,case['four'],False)
    trial = vector(case['four'][0])[3:]
    cap = lo+SLACK
    if 'five' in case:
        high,count = lower(m,h,w,case['five'],True)
        if high<=cap:
            raise ArithmeticError('insufficient improvement')
        branches += count
        edges = vector(case['edges'])
        rivals = [trial]+[vector(x) for x in case['rivals']]
        if (len(edges)!=6 or len(rivals)!=5 or edges[0] or edges[-1]!=1
                or any(u<=l for l,u in zip(edges,edges[1:]))):
            raise ValueError('bad omission cover')
        leaves = 0
        for i,fit in enumerate(rivals):
            try:
                if i:
                    leaves += upper(m,h,w,fit,cap,right=edges[i])
                if i<4:
                    leaves += upper(m,h,w,fit,cap,left=edges[i+1])
            except ArithmeticError as exc:
                raise ArithmeticError(('bin',i,exc.args)) from exc
        trial = vector(case['five'][0])[3:]
    else:
        leaves,high = 0,lo
    full = upper(m,h,w,trial,high+SLACK)
    m.cache_clear()
    return [case['sample'],case['h'],case['w'],digits(lo/2),digits(cap/2,True),
            digits(high/2),digits((high+SLACK)/2,True),5 if 'five' in case else 4,
            branches,leaves,full]


def powders(path):
    ds,*cols = source(path)
    return {name:tuple(((10/Q(str(d)))**2,Q(c,sum(col))) for d,c in zip(ds,col) if c)
            for name,col in zip(('A','B'),cols)}


def render(models):
    check_pi()
    out = io.StringIO()
    rows = csv.writer(out,lineterminator='\n')
    rows.writerow('sample age_limit ramp_width four_low four_high full_low full_high '
                  'readings_for_full_low age_parts omitted_bin_parts full_parts'.split())
    for case in json.loads(TRIALS.read_text()):
        if case['sample'] in models:
            rows.writerow(certify(case,models[case['sample']]))
    return out.getvalue()


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workbook',type=Path)
    parser.add_argument('--check',action='store_true')
    args = parser.parse_args()
    path = RESULTS/('ramp_powder.csv' if args.workbook else 'uptake_ramp.csv')
    data = render(powders(args.workbook) if args.workbook else {'pair':PAIR})
    if args.check:
        if path.read_text()!=data:
            raise SystemExit(f'output differs from {path}')
    else:
        path.write_text(data)
    print(data,end='')
