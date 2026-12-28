"""Robust differential controller. Proof by rational box arithmetic and Bernstein bounds."""
from fractions import Fraction as F
from math import ceil
import argparse,json
from pathlib import Path
from functools import lru_cache
from guarantee import T,bracket,enclosure,hull3
from path_model import COEF,N
from reach import combine,diff

UNIT=10**6
SHIFT=F(1,2000)
PEAK=(F(2,3),F(4,5),F(6,7))
MU=F(27,5)
POWER=F(49,500)
EPS=F(5,UNIT)         # independent ratio error per reading
ALPHA=F(1,1000)       # persistent relative ratio scale error
BETA=F(5,10000)       # per-observation magnitude scale error
HALF=F(20,UNIT)       # orientation imbalance
LOSS=F(10,UNIT)       # unavailable charge
GUARD=F(5,1000)
EDGE=F(51,1000)
R4=F(30,100000)
R6=F(20,UNIT)
ONE=F(1)


def dot4(weights):
    return tuple(sum(F(c,UNIT)*z for c,z in zip(row,weights)) for row in zip(*COEF))


EG=dot4(PEAK)
RG4=dot4([y-F(11,100)*u for y,u in zip([0,1,0],PEAK)])
RG6=dot4([y-F(6,1000)*u for y,u in zip([0,0,1],PEAK)])


def add(a,b):
    return a[0]+b[0],a[1]+b[1]


def mul(a,b):
    t=[x*y for x in a for y in b]
    return min(t),max(t)


def mag(a):
    return max(map(abs,a))


@lru_cache(maxsize=256)
def box(x0,x1,k0,k1):
    """Positive series enclosure. The first four inputs are integers in units 1/T."""
    lo=bracket(x1,k1,2)[0]
    hi=bracket(x0,k0,2)[1]
    qlo=enclosure(x0,k0,2,lo,False)
    qhi=enclosure(x1,k1,2,hi,True)
    tail=F(1,10**11)
    def moments(q):
        h=sum(F(t,T*(2*n+2)) for n,t in enumerate(q))
        v=sum(F(t,T*(2*n+2))*(F(1,2)-F(3,4)**(2*n+2)+F(1,4)**(2*n+2))
              for n,t in enumerate(q))
        return h,v
    h0,v0=moments(qlo)
    h1,v1=moments(qhi)
    h1+=tail
    v1+=tail
    m0,m1=v0/h1,v1/h0
    p0=(F(4*k0*lo,T*T)*h0)**2
    p1=(F(4*k1*hi,T*T)*h1)**2
    signals=[(m0,m1),(p0,p1),(m0*m0,m1*m1),(m0*p0,m1*p1),(p0*p0,p1*p1)]
    def spacing(side):
        t=F(3,4)+side*SHIFT
        # Y(t)+Y(1-t) - 2H. Each projected coefficient increases with t.
        terms=[]
        for n,(l,h) in enumerate(zip(qlo,qhi)):
            a=t**(2*n+1)+(1-t)**(2*n+1)-F(1,n+1)
            terms.append((a,(F(l,T),F(h,T))))
        limits=combine(terms)
        return limits[side>0]+side*tail
    derivative=mul((spacing(-1),spacing(1)),(1/(2*h1),1/(2*h0)))
    return (signals[0],signals[1],derivative,
            *(combine(zip(w,signals)) for w in (EG,RG4,RG6)))


def pair(d,p):
    dm=diff(d[0],p[0])
    dp=diff(d[1],p[1])
    sm=add(d[0],p[0])
    sp=add(d[1],p[1])
    # Exact difference of a quadratic by taking its gradient at the midpoint.
    g=EG
    am=combine([(g[0]-MU,(ONE,ONE)),(g[2],sm),(g[3]/2,sp)])
    ap=combine([(g[1]-POWER,(ONE,ONE)),(g[4],sp),(g[3]/2,sm)])
    dev=mag(add(mul(am,dm),mul(ap,dp)))
    w=combine([(MU,dm),(POWER,dp)])
    # Mirror reading of arbitrary but fixed shifted positions.
    taps=2*SHIFT*mag(diff(d[2],p[2]))
    ratio=taps*(1+ALPHA)+ALPHA*mag(dm)+2*EPS
    power=sp[1]*(2*BETA+BETA*BETA)
    drift=MU*ratio+POWER*power
    return (w[0]-drift,w[1]+drift,dev,drift,dev+drift,
            mag(diff(d[4],p[4])),mag(diff(d[5],p[5])),taps,mag(dm))


def windows(nx=10,nc=10):
    # X in [.125,.135], c in [.97,1.03], independent k within each pass.
    for r in (80,120):
        for i in range(nx):
            x,y=(125*T//1000+j*T//(100*nx) for j in (i,i+1))
            k0,k1=628*T//10000,638*T//10000
            d=box(x,y,k0,k1)
            for j in range(nc):
                a,b=(97*T//100+t*6*T//(100*nc) for t in (j,j+1))
                p=box(x*a//T,y*b//T,k0*r//100,k1*r//100)
                w=pair(d,p)
                lo,hi=w[:2] if r==80 else (-w[1],-w[0])
                yield (lo,hi,*w[2:],d[3][1]+F(11,10*UNIT),p[3][1]+F(11,10*UNIT))


def extrema():
    names=('smallest_signal','largest_signal','linearization','instrument','combined',
           'max_quartic','max_sixth','tap_ratio','max_dm','strip_peak_excess','deposit_peak_excess')
    rows=zip(*windows())
    return dict(zip(names,(ceil(max(v)*UNIT) if i else int(min(v)*UNIT) for i,v in enumerate(rows))))


def bound(meta):
    import itertools
    assert meta['smallest_signal']>0 and meta['largest_signal']<GUARD*UNIT
    assert meta['max_quartic']<=R4*UNIT and meta['max_sixth']<=R6*UNIT
    assert meta['strip_peak_excess']<=EDGE*UNIT
    # Ideal-inverse edge discrepancy is the observed ledger plus bounded error.
    accum=GUARD+N*F(meta['combined'],UNIT)
    k=[F(-1,2),F(3,2),F(0),F(0)]
    h4=[F(1,5),F(-6,5),F(1),F(0)]
    h6=[F(2,7),F(-9,7),F(0),F(1)]
    beta=[c+F(11,100)*a+F(6,1000)*b for c,a,b in zip(k,h4,h6)]
    peak=F(0)
    for s,t,u in itertools.product((-1,1),repeat=3):
        g=[ONE,EDGE,F(0),F(0)]
        for i in range(4):
            g[i]+=s*accum*beta[i]+N*(t*R4*h4[i]+u*R6*h6[i])
        peak=max(peak,hull3(g))
    error=N*(F(22,10*UNIT)+F(46,100)*HALF+F(133,100)*LOSS)+F(23,100)*HALF
    total=F(9,10)*(peak+error)
    return dict(max_edge_ledger_with_error=float(accum),prefix_before_profile_error=float(peak),
                remaining_corrections=float(error),uniform_stock_mAh_cm2=float(total),
                headroom_mAh_cm2=float(1-total))


def report():
    e=extrema()
    return dict(bounds_ppm=e,acceptance=bound(e))


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--write',action='store_true')
    dest=Path(__file__).with_name('differential.json')
    data=json.dumps(report(),indent=2)+'\n'
    print(data,end='')
    if p.parse_args().write:
        dest.write_text(data)
    elif data!=dest.read_text():
        raise ValueError('changed differential bound')
