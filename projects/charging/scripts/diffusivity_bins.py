"""C40. Joint size and diffusivity uncertainty for the Li et al. point exports."""
import argparse
import csv
from dataclasses import dataclass
from fractions import Fraction as F
import io
from math import exp, fsum, isqrt, pi, sqrt
from pathlib import Path

import channel_order as ch
from diffusivity_order import SCALE, exponential

OUTPUT = ch.q.BASE / 'results/diffusivity_bins.csv'
# Candidate brackets from exploratory numerical searches. Only the interval
# tests, never the search or its grid, determine validity.
CHECKS = (('0.15', '1.0004611', '15361.61'), ('0.20', '1.0178684', '8354.98'),
          ('0.25', '1.0339605', '7248.05'), ('0.50', '1.0957899', '4871.61'),
          ('0.75', '1.1555085', '49.035'), ('1', '1.2297891', '46.022'))
WIDTH = F(1, 10**7)


@dataclass(frozen=True)
class Bin:
    fast: F  # 1 / lower diameter squared
    slow: F  # 1 / upper diameter squared
    a: int   # both columns use the same (implicit) denominator
    b: int


def bins(ds, a, b):
    if (not len(ds)==len(a)==len(b) or len(ds)<2 or min(a)<0 or min(b)<0
            or min(sum(a),sum(b))<=0):
        raise ValueError('invalid histograms')
    ch.edges(ds)  # check labels
    d = [F(str(x)) for x in ds]
    edges = [d[0]**3/d[1], *(x*y for x,y in zip(d,d[1:])), d[-1]**3/d[-2]]
    return [Bin(1/l,1/h,x*sum(b),y*sum(a))
            for l,h,x,y in zip(edges,edges[1:],a,b) if x or y]


def root_bounds(x):
    i = isqrt((x.numerator*SCALE*SCALE)//x.denominator)
    return i, i+1


def equal_threshold(data):
    """Prove increasing concave order up to the sharp last-bin obstruction."""
    last, pen = data[-1],data[-2]
    if last.b or not pen.b or last.fast!=pen.slow or pen.a<=pen.b:
        raise ValueError('requires touching terminal channels with larger A mass')
    if any(i.slow!=j.fast for i,j in zip(data,data[1:])):
        raise ValueError('certificate requires contiguous occupied bins')
    eta = F(last.a,pen.b)
    if not 0<eta<1:
        raise ValueError('requires an interior threshold')
    tail = lower = 0
    for item in reversed(data):
        after = tail
        tail += item.a-item.b
        diff = min(after,tail)-eta*min(item.a,item.b)
        l,h = root_bounds(item.slow),root_bounds(item.fast)
        lower += diff*(h[0]-l[1] if diff>=0 else h[1]-l[0])
        if lower<0:
            raise ArithmeticError('integrated reciprocal order failed')
    if tail or lower<=0:
        raise ArithmeticError('weight balance or strict margin failed')
    return eta


def combine(ax, ay, bx, by, eta):
    """X is the small diameter, Y the large. Inputs include class weights."""
    return ((eta.denominator-eta.numerator)*min(ax-bx,ay-by)
            +eta.numerator*(ax-by))


def rates(data, ratio):
    # One-sided bins need only their adverse endpoint.
    return [(i.fast, i.slow if i.b else i.fast,
             ratio*i.fast if i.a else ratio*i.slow, ratio*i.slow, i.a, i.b)
            for i in data]


def early(data, eta, ratio, s):
    # Lower bound on the linear coefficient using exact integer root brackets.
    total = 0
    second = 0
    for i in data:
        x,y,a,b = i.fast,i.slow,i.a,i.b
        u,v = ratio*x,ratio*y
        total += combine(-a*root_bounds(x)[1],-a*root_bounds(y)[1],
                         -b*root_bounds(u)[0],-b*root_bounds(v)[0],eta)
        second += b*u
    # sqrt(pi)*ell = sqrt(s)/(2 sqrt(pi)) < sqrt(s/12)
    return total>0 and 12*total**2 > s*(SCALE*eta.denominator*second)**2


def modes(k, base, s):
    """Directed integer values and negative derivatives, after scaling by exp(base*s)."""
    if not k>=base>=0 or k<=0 or s<=0:
        raise ValueError('invalid spectral scale')
    x,X = exponential((k-base)*s)
    q,Q = exponential(k*s)
    q2,Q2 = q*q,Q*Q
    y = q2*q//(SCALE*SCALE)
    Y = (Q2*Q+SCALE*SCALE-1)//(SCALE*SCALE)
    n = lo = hi = c = d = 0
    while True:
        n += 1
        lo += x//(n*n)
        hi += (X+n*n-1)//(n*n)
        c += x
        d += X
        if X<=SCALE>>84:
            break
        x,X = x*y//SCALE,(X*Y+SCALE-1)//SCALE
        y,Y = y*q2//(SCALE*SCALE),(Y*Q2+SCALE*SCALE-1)//(SCALE*SCALE)
    # Truncated slope magnitude = k sum x_n - base sum x_n/n^2.
    down = (k*c-base*hi).__floor__()
    up = (k*d-base*lo).__ceil__()
    return lo,hi+X,down,up


def evaluator(classes, eta):
    unique = sorted({v for x,y,u,w,a,b in classes
                     for v in ([x,y] if a else [])+([u,w] if b else [])})
    base = unique[0]

    def at(s):
        if s<=0:
            raise ValueError('positive scaled time required')
        return {k:modes(k,base,s) for k in unique}

    def delta(A,B):
        def value(u,k,m):
            return m*u[k] if m else 0
        return sum(combine(value(A,x,a),value(A,y,a),value(B,u,b),value(B,w,b),eta)
                   for x,y,u,w,a,b in classes)
    return at,delta


def counterexample(data, eta, ratio, s):
    if ratio<1 or not 0<=eta<=1:
        raise ValueError('requires ratio >= 1 and TV fraction in [0,1]')
    at,delta = evaluator(rates(data,ratio),eta)
    values = at(s)
    if delta({k:t[1] for k,t in values.items()},{k:t[0] for k,t in values.items()})>=0:
        raise ArithmeticError('no strictly negative witness')


def certify(data, eta, ratio):
    """Verify all finite positive times by two tails and convex subdivision."""
    if ratio<=1 or not 0<=eta<=1:
        raise ValueError('expected ratio > 1 and TV fraction in [0,1]')
    classes = rates(data,ratio)
    l,h = F(1,32),F(16384)
    if not early(data,eta,ratio,l):
        raise ArithmeticError('early test failed')
    base, mass = data[-1].fast,data[-1].a
    if data[-1].b or min(w for x,y,u,w,a,b in classes if b)<=base:
        raise ArithmeticError('terminal ordering')
    while 2*sum(b*exponential((w-base)*h)[1] for x,y,u,w,a,b in classes if b)>=mass*SCALE:
        h *= 2

    at,delta = evaluator(classes,eta)
    def visit(l,h,left,right,depth=0):
        m = (l+h)/2
        t = at(m)
        p,q = (h-m).as_integer_ratio()
        # Lower tangent of A versus upper chord of B at both ends. Scale
        # all terms by q so combining the local minima stays integral.
        low = {k:q*z[0]+p*z[2] for k,z in t.items()}
        high = {k:q*z[0]-p*z[3] for k,z in t.items()}
        if (delta(low,{k:q*z[1] for k,z in left.items()})>0 and
                delta(high,{k:q*z[1] for k,z in right.items()})>0):
            return 1
        if depth>=48:
            raise ArithmeticError('subdivision failed')
        return visit(l,m,left,t,depth+1)+visit(m,h,t,right,depth+1)

    return visit(l,h,at(l),at(h)),int(h)


def gap(data, eta, ratio, length):
    """Independent floating check at moderate lengths by direct sphere series."""
    if ratio<1 or not 0<=eta<=1 or length<=0:
        raise ValueError('invalid point comparison')
    s = (2*pi*length)**2
    def term(k):
        z = s*float(k)
        return fsum(exp(-z*n*n)/(n*n) for n in range(1,2001) if z*n*n<100)
    return (6/pi**2)*fsum(combine(a*term(x),a*term(y),b*term(u),b*term(v),eta)
                         for x,y,u,v,a,b in rates(data,ratio))/(eta.denominator*sum(i.a for i in data))


def analyze(ds,a,b):
    data = bins(ds,a,b)
    threshold = equal_threshold(data)
    shared,separate = ch.margins(ds,a,b,1.)[1:]
    for raw,ratio,point in [(F(0),'1',None),(threshold,'1',None),*CHECKS]:
        eta,lo = F(raw),F(ratio)
        hi = lo
        intervals = cutoff = witness = ''
        if point:
            hi += WIDTH
            counterexample(data,eta,lo,F(point))
            intervals,cutoff = certify(data,eta,hi)
            witness = sqrt(float(point))/(2*pi)
        same = gap(data,eta,F(1),1.)
        witness_gap = gap(data,eta,lo,witness) if point else ''
        if point and witness_gap>=0:
            raise ArithmeticError('direct series disagrees at witness')
        if abs(same-(shared+float(eta)*(separate-shared)))>1e-13:
            raise ArithmeticError('C38 check failed')
        yield dict(tv=float(eta),tv_exact=str(eta),ratio_lower=float(lo),ratio_upper=float(hi),
                   proof='integrated' if not point else 'interval',witness_s=point or '',
                   witness_length_um=witness,intervals=intervals,tail_s=cutoff,
                   gap_equal_1um=same,gap_upper_1um=gap(data,eta,hi,1.),
                   gap_lower_witness=witness_gap,
                   gap_equal_witness=gap(data,eta,F(1),witness) if point else '')


def encode(rows):
    rows = list(rows)
    buf = io.StringIO()
    writer = csv.writer(buf,lineterminator='\n')
    writer.writerow(rows[0])
    for row in rows:
        # Near a tie the unscaled floating gap loses significant digits.
        # The sign check above uses directed arithmetic before any reporting.
        writer.writerow(format(v,'.5g' if k.startswith('gap_') and k.endswith('_witness')
                               else '.10g' if k.startswith('gap_') else '.12g')
                        if isinstance(v,float) else v for k,v in row.items())
    return buf.getvalue().encode()


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workbook',type=Path,required=True)
    parser.add_argument('--write',action='store_true')
    args = parser.parse_args()
    result = encode(analyze(*ch.source(args.workbook)))
    if args.write:
        OUTPUT.write_bytes(result)
    elif OUTPUT.read_bytes()!=result:
        raise SystemExit('C40 results changed')
    print('Checked C40 equal-diffusivity threshold and six continuous-time certificates.')
