"""All outward two-edge current splits. Rational interval bounds for a blind policy."""
from path_model import N,ORDER,series
from guarantee import T,divide,enclosure
from math import comb,sqrt
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path
import json,argparse


@lru_cache(maxsize=1024)
def coefficients(d):
    """Three polynomials A, D, B. Rounded direction in the final dimension."""
    a,diff,b=[],[],[]
    for n in range(ORDER+1):
        terms=[comb(2*n+1,2*j)*d**(2*j)/4**n for j in range(n+1)]
        def ends(t):
            return tuple(divide(t.numerator*T,t.denominator,m) for m in (False,True))
        a.append(ends(sum(terms)))
        diff.append(ends(sum([v*2*(n-j) for j,v in enumerate(terms)])))
        b.append(ends(sum(terms[:-1])))
    return a,diff,b


def dot(v,w,side):
    return sum(a*b[side] for a,b in zip(v,w))


@lru_cache(maxsize=32768)
def initial(x,k,d):
    """Rational enclosure of u from u Sum q_n A_n = 1. Float only proposes."""
    a,_,_=coefficients(d)
    weights=[s[0]/T for s in a[:8]]
    u=.94
    for j in range(6):
        y=series(4*sqrt((x/T)**2+(k/T*u)**2),8*(k/T*u)**2,7)
        u=1/sum(r*w for r,w in zip(y,weights))
    lo,hi=round(u*T)-10**7,round(u*T)+10**7
    assert lo*dot(enclosure(x,k,2,lo,True),a,1)+T**2*10000 < T**3
    assert hi*dot(enclosure(x,k,2,hi,False),a,0)>T**3
    return lo,hi


def upper(x,k0,k1,d0,d1,edge):
    """Upper bound on E-1 (edge) or C-1 (center) over a rectangle."""
    if edge:
        u=initial(x,k0,d0)[1]
        w=coefficients(d1)[1]
        q=enclosure(x,k1,2,u,True)
        return divide(u*dot(q,w,1),T*T,True)+10**5
    u=initial(x,k1,d1)[0]
    w=coefficients(d0)[2]
    q=enclosure(x,k0,2,u,False)
    return -divide(u*dot(q,w,0),T*T,False)


def report(nd=100,nk=100):
    """d is the distance from the center to the zero-flux point in half lengths."""
    x=1303*T//10000
    k=6328*T//100000
    worst=-10*T
    for i in range(nk):
        k0,k1=(divide(k*(4*nk+2*j),5*nk,j==i+1) for j in (i,i+1))
        centers=[upper(x*103//100,k0,k1,F(j,nd),F(j+1,nd),False) for j in range(nd)]
        for j in range(nd):
            e=upper(x*97//100,k0,k1,F(j,nd),F(j+1,nd),True)
            # A common passive boundary law in both possible worlds implies
            # d_+ >= (12/13) d_-. Only this inequality is required.
            l=j*12//13
            c=max(centers[l:])
            if e+2*c>worst:
                worst=e+2*c
                q=dict(d_minus_bin=j,d_plus_bin=centers.index(c,l),rate_bin=i)
    return dict(distance_bins=nd,rate_bins=nk,**q,
                weighted_gap_ppm=-worst*1e6/T,
                required_mAh_cm2=float(F(9,10)*(1-F(N*worst,3*T))))


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--write',action='store_true')
    dest=Path(__file__).with_name('passive.json')
    data=json.dumps(report(),indent=2)+'\n'
    print(data,end='')
    if p.parse_args().write:
        dest.write_text(data)
    elif data!=dest.read_text():
        raise ValueError('changed passive bound')
