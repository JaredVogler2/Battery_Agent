"""C42. Exact histogram bounds for the normalized second moment of diffusion time."""
import argparse
import csv
from fractions import Fraction as F
from itertools import product
import io
from math import comb
from pathlib import Path

import channel_order as ch
from diffusivity_bins import bins

OUTPUT = ch.q.BASE / 'results/size_moments.csv'
WIDTH = F(1,10**11)


def intervals(ds,a,b):
    raw = bins(ds,a,b)
    total = sum(r.a for r in raw)
    return [(1/r.fast,1/r.slow,F(r.a,total),F(r.b,total)) for r in raw]


def point(ds,weights):
    w = ch.normalized(weights)
    x = [F(str(d))**2 for d in ds]
    return sum(p*y*y for p,y in zip(w,x))/sum(p*y for p,y in zip(w,x))**2


def extrema(rows):
    """Sharp min and max of E[X²]/E[X]² given (lower, upper, mass) for X."""
    rows = [(F(l),F(h),F(w)) for l,h,w in rows]
    if sum(w for l,h,w in rows)!=1 or any(l<=0 or l>h or w<0 for l,h,w in rows):
        raise ValueError('positive intervals and probability weights required')
    # Find the exact root of E[clip(c)^2-c clip(c)] = 0 by linear interpolation.
    def moments(c):
        u = [(min(h,max(l,c)),w) for l,h,w in rows]
        return sum(w*x for x,w in u),sum(w*x*x for x,w in u)
    for t in sorted({z for l,h,w in rows for z in (l,h)}):
        m,v = moments(t)
        f = v-t*m
        if f==0:
            c = t
            break
        if f<0:
            c = left+(t-left)*last/(last-f)
            break
        left,last = t,f
    m,v = moments(c)
    if v!=c*m:
        raise ArithmeticError('clip root')
    minimum = v/(m*m)

    # Upper convex-hull edges in order of decreasing secant slope.
    m = sum(w*l for l,h,w in rows)
    v = sum(w*l*l for l,h,w in rows)
    maximum = v/(m*m)
    mstar,vstar = m,v
    for l,h,w in sorted(rows,key=lambda r:r[0]+r[1],reverse=True):
        slope = l+h
        stop = m+w*(h-l)
        # Along this segment K=(v+slope*(x-m))/x².
        x = min(stop,max(m,2*(m-v/slope)))
        candidate = v+slope*(x-m)
        if candidate>maximum*x*x:
            maximum = candidate/(x*x)
            mstar,vstar = x,candidate
        v,m = v+slope*(stop-m),stop
    # Independent dual check, valid for all conditional distributions.
    c = vstar/mstar
    if sum(w*max(l*l-2*c*l,h*h-2*c*h) for l,h,w in rows)!=-vstar:
        raise ArithmeticError('upper supporting line failed')
    if not 1<=minimum<=maximum:
        raise ArithmeticError('moment order')
    return minimum,maximum


def fraction_bounds(rows,power):
    """Exact bounds for E_B[X^power]/E_A[X^power] with common bin laws."""
    def limit(sign):
        z = F(0)
        for _ in range(len(rows)+3):
            a_sum = b_sum = F(0)
            for l,h,a,b in rows:
                x = (h if sign*(b-z*a)>0 else l)**power
                a_sum += a*x
                b_sum += b*x
            if b_sum==z*a_sum:
                return z
            z = b_sum/a_sum
        raise ArithmeticError('ratio iteration')
    return limit(-1),limit(1)


def parameters(rows):
    lo = sum(b*l*l for l,h,a,b in rows)/sum(b*h for l,h,a,b in rows)
    hi = sum(b*h*h for l,h,a,b in rows)/sum(b*l for l,h,a,b in rows)
    return fraction_bounds(rows,1),fraction_bounds(rows,2),(lo,hi)


def reduce_support(rows,sign):
    """Pin bins at endpoints forced by first-order optimality in all moment boxes."""
    rows = list(rows)
    while True:
        p,q,z = parameters(rows)
        changed = False
        for i,(l,h,a,b) in enumerate(rows):
            if l==h:
                continue
            convex = min(sign*(b-a*y) for y in q)>=0
            test = (l+h,) if convex else (2*l,2*h)
            slopes = [sign*((b-a*Y)*s - 2*Z*(b-a*P))
                      for P,Y,Z,s in product(p,q,z,test)]
            if min(slopes)>0 or max(slopes)<0:
                value = h if min(slopes)>0 else l
                rows[i] = (value,value,a,b)
                changed = True
        if not changed:
            break
    free = []
    for i,(l,h,a,b) in enumerate(rows):
        if l!=h:
            curv = [sign*(b-a*y) for y in q]
            if min(curv)<=0<=max(curv):
                raise ArithmeticError('undetermined support shape')
            free.append((i,min(curv)>0))
    return rows,free


def add(a,b,scale=1):
    c = a.copy()
    for key,x in b.items():
        c[key] = c.get(key,F(0))+scale*x
    return c


def multiply(a,b):
    c = {}
    for (i,j),x in a.items():
        for (s,t),y in b.items():
            key = i+s,j+t
            c[key] = c.get(key,F(0))+x*y
    return c


def polynomials(rows,free):
    """Moments in the two unresolved coordinates, coded in ascending powers."""
    if len(free)!=2:
        raise ArithmeticError('this certificate expects two unresolved bins')
    coords = {i:(e,mix) for (i,mix),e in zip(free,[(1,0),(0,1)])}
    ma,mb,va,vb = {},{},{},{}
    for i,(l,h,a,b) in enumerate(rows):
        m,v = {(0,0):l},{(0,0):l*l}
        if i in coords:
            key,mix = coords[i]
            m[key] = h-l
            if mix:
                v[key] = h*h-l*l
            else:
                v = multiply(m,m)
        ma,mb = add(ma,m,a),add(mb,m,b)
        va,vb = add(va,v,a),add(vb,v,b)
    return ma,mb,va,vb


def evaluate(poly,x,y):
    return sum(v*x**i*y**j for (i,j),v in poly.items())


def bernstein(poly):
    """Convert a polynomial of bidegree <= (4,4) to the unit-square basis."""
    if any(max(i,j)>4 for i,j in poly):
        raise ValueError('unexpected polynomial degree')
    def value(u,v):
        return sum(c*F(comb(u,i),comb(4,i))*F(comb(v,j),comb(4,j))
                   for (i,j),c in poly.items() if i<=u and j<=v)
    return [[value(i,j) for j in range(5)] for i in range(5)]


def split(row):
    left,right = [],[]
    while row:
        left.append(row[0])
        right.append(row[-1])
        row = [(x+y)/2 for x,y in zip(row,row[1:])]
    return left,right[::-1]


def certify(grid,depth=0):
    if all(x>=0 for row in grid for x in row):
        return 1
    if depth>=50 or any(grid[i][j]<0 for i,j in product((0,-1),repeat=2)):
        raise ArithmeticError('negative or unresolved polynomial')
    halves = [split(row) for row in grid]
    # Transpose at each split to alternate axes.
    return sum(certify(list(zip(*(r[k] for r in halves))),depth+1) for k in (0,1))


def shared(rows,sign):
    """Certify a lower (-1) or upper (+1) bound for K_B/K_A on the Li histograms."""
    fixed,free = reduce_support(rows,sign)
    ma,mb,va,vb = polynomials(fixed,free)
    num = multiply(vb,multiply(ma,ma))
    den = multiply(va,multiply(mb,mb))
    def ratio(pair):
        return evaluate(num,*pair)/evaluate(den,*pair)
    # The interior coordinate came from exploratory search. No assumption
    # about the optimizer is used by the subsequent polynomial certificate.
    candidates = list(product((F(0),F(1)),repeat=2))+[(F(1),F('0.03917415'))]
    pair = max(candidates,key=lambda p:sign*ratio(p))
    witness = ratio(pair)
    bound = witness if sign>0 else witness-WIDTH
    poly = add({key:sign*bound*x for key,x in den.items()},num,-sign)
    leaves = certify(bernstein(poly))
    ka = evaluate(va,*pair)/evaluate(ma,*pair)**2
    kb = evaluate(vb,*pair)/evaluate(mb,*pair)**2
    if kb/ka!=witness:
        raise ArithmeticError('ratio identity')
    return ka,kb,bound,leaves


def analyze(ds,a,b):
    rows = intervals(ds,a,b)
    ka,kb = point(ds,a),point(ds,b)
    amin,amax = extrema((l,h,p) for l,h,p,q in rows)
    bmin,bmax = extrema((l,h,q) for l,h,p,q in rows)
    if not amin<=ka<=amax or not bmin<=kb<=bmax:
        raise ArithmeticError('point labels outside ranges')
    def result(name,x,y,bound=None,leaves=''):
        ratio = y/x
        if bound is None:
            bound = ratio
        return dict(case=name,K_A=float(x),K_B=float(y),ratio=float(ratio),
                    ratio_lower=float(min(bound,ratio)),ratio_upper=float(max(bound,ratio)),
                    boxes=leaves,K_A_exact=str(x),K_B_exact=str(y),
                    ratio_lower_exact=str(min(bound,ratio)),ratio_upper_exact=str(max(bound,ratio)))
    yield result('labels',ka,kb)
    yield result('independent_ratio_min',amax,bmin)
    yield result('independent_ratio_max',amin,bmax)
    yield result('shared_ratio_min',*shared(rows,-1))
    yield result('shared_ratio_max',*shared(rows,1))


def encode(rows):
    rows = list(rows)
    buf = io.StringIO()
    w = csv.writer(buf,lineterminator='\n')
    w.writerow(rows[0])
    for row in rows:
        w.writerow(format(x,'.13g') if isinstance(x,float) else x for x in row.values())
    return buf.getvalue().encode()


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workbook',type=Path,required=True)
    parser.add_argument('--write',action='store_true')
    args = parser.parse_args()
    output = encode(analyze(*ch.source(args.workbook)))
    if args.write:
        OUTPUT.write_bytes(output)
    elif output!=OUTPUT.read_bytes():
        raise SystemExit('C42 results changed')
    print('Checked C42 sharp marginal moments and both shared-law ratio certificates.')
