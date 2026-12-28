"""Origin span of five probes. Exact endpoint certificates, no time mesh.

Run here with Python 3.10+. See README.md for the adversary and proof.
"""
import csv
from functools import lru_cache
from io import StringIO
from fractions import Fraction as F
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from span_lower import (a,b,A,B,d,D,j,rho,K,oracle,X,Y,E,FIRST_MAX)
from span_replay import old_data


def check(ok):
    if not ok:
        raise ArithmeticError('certificate failed')


def start_floor():
    """Zero mismatch is enough for all the historical specimen curves."""
    samples = list(old_data())
    lows = [(t+alpha*q,q) for t,alpha,q,h in samples]
    highs = [(t+alpha*q,q) for t,alpha,l,q in samples]
    check(len(samples)==6 and all(z<=h+max(0,t-s)
          for t,z in lows for s,h in highs))
    check(max(z-max(0,t-K) for t,z in lows)==a)
    check(min(h+max(0,K-s) for s,h in highs)==b)
    return max(z-t for t,z in lows)


MIN_RETURN = B*start_floor()+rho
H = {n:oracle(n,n-1) for n in range(1,5)}
FULL = {n:oracle(n,n) for n in range(5)}
G42 = oracle(4,2)
P0,P1,P2 = (g.at_Y()(g.inverse(b)) for g in (H[4],G42,H[3]))
# Split the two high-lead cases for reuse of short affine witnesses.
WIDTH = F('.0085')
SPAN_LIMIT = F(216,120)


def high(g,u):
    return g.at_Y()(g.inverse(u))


def first(n,v):
    return high(FULL[n-1],H[n](v))


@lru_cache(None)
def gap(n,k,c):
    """Minimum gap from first origin to (k+1)st in n consecutive probes."""
    check(0<k<n<=4)
    return k*E(c)+first(n-k,c)-H[n-1].at_X()(c)


def structural():
    check(j*2>=B*D and D<d and A<1 and A>B>0)
    check(FIRST_MAX+j+SPAN_LIMIT<K and FULL[4](a)<b)
    check(0<P0<P1<P1+WIDTH<P2<P2+WIDTH<FIRST_MAX)
    # H[n] = free-round capacity of n probes in n-1 rounds, or an
    # affine majorant. Check the active linear inequalities over [a,b-d].
    for n in range(2,5):
        f = H[n-1]
        g = FULL[n-1]
        for t in (a,b-d):
            check(H[n](t)>g(t)>=f(t))
            check(f(t)>=FULL[n-2](t))
            check(f.at_X()(f.inverse(H[n](t)))>=g.at_X()(t))
            check(H[n](t)>=f(f.advance(t,1)))
            check(f.at_X()(t)>=f.at_Y()(t))
        for k in range(1,n):
            # The derivative for replacing the child low by c.
            slope = first(n-k,F(1))-first(n-k,F(0))
            check(slope>0 and (k-1)*B+slope>=f.at_X().m)
            check(gap(n,k,b-d)>=gap(n,k,a)>0)


def gate(x,z):
    """No later commitment with lead >=z on silence before E(g)."""
    m = min(x,z)
    g = FULL[3].at_X().inverse(m)
    check(a<g and FULL[3](g)<b and max(x,z)<X(g,b))
    return E(g)


def overlap(v,u,c):
    """Gap necessary among the last three origins for posterior [v,u].

    Lower bounds on their successive gaps are gap(3,1,c) and gap(2,1,c)
    from a different history. Verify failure if only 1 -> 3 is available.
    """
    check(a<v<u<=b and u>FULL[2](v))
    f = H[2]
    p0,p1 = high(f,u),f.at_X()(v)
    check(p0<=p1)
    check(p0>FULL[1].at_X()(v) and p1<high(FULL[1],u))
    # A fixed pair of possible child intervals works across all [p0,p1].
    w = p0+j+(1-B)*(v+D)
    z = p1-j+(1-A)*(u-D)
    check(v+d<w<u and v<z<u-d)
    check(Y(z,z+d)>X(w-d,w))
    width = X(v,u)-Y(v,u)
    check(0<width<min(gap(3,1,c),gap(2,1,c),E(v)))
    # A large third or fourth gap. Take the smaller bound only at the end.
    return E(v)-width+min(gap(4,1,c)+gap(2,1,c),gap(4,2,c))


def raise_four(c,extra):
    """An early first answer leaves four probes needing four rounds."""
    basic = gap(4,3,c)
    if not extra:
        return basic
    u = H[4](c)
    f = H[3]
    v = f.inverse(u)+extra
    check(f.at_X()(c)+extra<=Y(v,u))
    # Second lead at or above the shifted pivot leaves a higher child low.
    increase = ((2*B+A)/f.at_X().m-1)*extra
    check(increase>0)
    # A lower lead can retain [v,u], needing communication among the last 3.
    return min(basic+increase,overlap(v,u,c))


def family(x,k,extra=F(0),extension=F(0)):
    if k==0:
        v = H[4].inverse(b)
        check(x<=P0)
        return {'late':3*E(v)+first(1,v)-x}
    if k==1:
        v = G42.inverse(b)
        check(P0<=x<=P1 and x<X(v,b) and FULL[3].at_X().inverse(x)<v)
        return {'gate':gate(x,x)+2*E(v)+first(1,v)-x}

    c = H[4].at_X().inverse(x)
    check(a<c and H[4](c)<b and x<X(c,b))
    if k==2:
        v = H[3].inverse(b)
        z = P2
        check(P1<=x<=z)
        # No other useful commitment until the gate. Three rounds needed.
        waste = gate(x,z)+2*E(v)+first(1,v)-x
    else:
        check(k==3 and P2<=x<=FIRST_MAX)
        v = H[3].at_X().inverse(x)
        z = H[3].at_Y()(v)
        check(z<=x and H[3](v)<b)
        # Bound r even if it is useless for the three-round adversary.
        w = FULL[3].at_X().inverse(x)
        z0 = FULL[3].at_Y()(w)
        check(a<w<v and z0<z and FULL[3](w)<b and x<X(w,b))
        check(gate(x,z0)<E(w))
        r0 = gate(x,z0)+z0-x
        check(r0>0)
        waste = r0+gap(4,1,c)+gap(3,2,v)
    m = min(x,z)
    h = H[3].at_X().inverse(m)
    q = h+extension
    bound = gate(x,z)
    check(a<h<=q<v and H[3](h)<b)
    check(max(x,z)<X(v,b) and bound<E(h)<=E(q)<bound+MIN_RETURN)
    # Another origin committed before an early r would waste a test.
    check(z+gap(4,1,c)>X(h,b))
    check(bound+z-x>0)
    results = {
        'wasted':waste,
        'early':bound+z-x+gap(4,1,c)+gap(3,2,h),
        'delayed':E(q)+z-x+raise_four(c,extra)}
    if extension:
        u = m+j+(1-B)*(q+D)
        check(u<b)
        results['middle'] = E(h)+z-x+overlap(q,u,c)
    return results


# Each alternative is affine or a minimum of affine prices on this piece.
# Open upper endpoints use the left-hand limit. For negative first leads
# the line in family 0 continues and is larger still.
PIECES = (
    (0,F(0),P0,0,0),
    (1,P0,P1,0,0),
    (2,P1,P1+WIDTH,F('.0135'),F('.017')),
    (2,P1+WIDTH,P2,0,0),
    (3,P2,P2+WIDTH,F('.012'),0),
    (3,P2+WIDTH,FIRST_MAX,0,0))


def prices():
    structural()
    for k,l,r,e,z in PIECES:
        left,right = (family(t,k,e,z) for t in (l,r))
        for action in left:
            yield k,l,r,action,left[action]*120,right[action]*120


def lower():
    return min([SPAN_LIMIT*120]+[min(l,r) for *_,l,r in prices()])


def table():
    f = StringIO()
    w = csv.writer(f,lineterminator='\n')
    w.writerow(('case','first_left_Ah','first_right_Ah','branch',
                'lower_at_left_min','lower_at_right_min'))
    for row in prices():
        w.writerow([f'{float(t):.10f}' if isinstance(t,F) else t for t in row])
    return f.getvalue()


if __name__=='__main__':
    path = HERE/'bounds.csv'
    if sys.argv[1:]==['--write']:
        path.write_text(table())
    check(path.read_text()==table())
    print('Five-assay span, minutes >=',lower(),'~',float(lower()))
