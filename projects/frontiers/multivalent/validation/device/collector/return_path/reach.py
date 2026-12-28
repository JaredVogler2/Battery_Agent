"""Rational enclosure of the feedback acceptance gate, arbitrary 499-step contrasts.

Nominal design point only, X=.1303 K=.06328. No observed contrast is an input.
"""
from fractions import Fraction as F
from pathlib import Path
from math import ceil
import json,argparse
from guarantee import T,bracket,enclosure,GUARD,TOL4,TOL6
from path_model import COEF


def combine(products):
    terms=[(a*c,b*c) for c,(a,b) in products]
    return sum(min(v) for v in terms),sum(max(v) for v in terms)


def diff(a,b):
    return a[0]-b[1],a[1]-b[0]


def readings(x,y,k):
    lo=bracket(y,k,2)[0]
    hi=bracket(x,k,2)[1]
    def pieces(a,u,up):
        q=enclosure(a,k,2,u,up)
        h=sum(F(t,T*(2*n+2)) for n,t in enumerate(q))
        v=sum(F(t,T*(2*n+2))*(F(1,2)-F(3,4)**(2*n+2)+F(1,4)**(2*n+2))
              for n,t in enumerate(q))
        # All omitted coefficients are positive and the tail <= 1e-11.
        r=F(int(up),10**11)
        return h+r,v+r
    h0,v0=pieces(x,lo,False)
    h1,v1=pieces(y,hi,True)
    m0,m1=v0/h1-F(2,10**6),v1/h0+F(2,10**6)
    p0=(F(4*k*lo,T*T)*h0*F(1999,2000))**2
    p1=(F(4*k*hi,T*T)*h1*F(2001,2000))**2
    assert 0<m0<m1<F(2,100) and 0<p0<p1<F(41,1000)
    signals=[(m0,m1),(p0,p1),(m0*m0,m1*m1),(m0*p0,m1*p1),(p0*p0,p1*p1)]
    def field(weights):
        return combine((sum(F(c,10**6)*z for c,z in zip(row,weights)),box)
                       for row,box in zip(zip(*COEF),signals))
    peak=[F(2,3),F(4,5),F(6,7)]
    return [field(peak),field([y-F(11,100)*u for y,u in zip([0,1,0],peak)]),
            field([y-F(6,1000)*u for y,u in zip([0,0,1],peak)])]


def certificate():
    x=1303*T//10000
    k=6328*T//100000
    d=readings(x,x,k)
    assert d[0][1]<F(53,1000)-F(20,10**6)
    data=[]
    for r in (80,120):
        signs=[]
        residual=[]
        maximum=0
        for j in range(30):
            p=readings(x*(485+j)//500,x*(486+j)//500,k*r//100)
            maximum=max(maximum,p[0][1])
            dg,a,b=[diff(s,v) for s,v in zip(d,p)]
            signs.extend(dg if r==80 else [-e for e in dg])
            residual.append((max(map(abs,a)),max(map(abs,b))))
        e4,e6=map(max,zip(*residual))
        assert maximum<F(60,1000)-F(20,10**6)
        assert min(signs)>0 and max(signs)<F(str(GUARD))
        assert e4<F(str(TOL4)) and e6<F(str(TOL6))
        def up(t):
            return ceil(t*10**6)
        data.append(dict(rate_percent=r,min_signed_edge_ppm=int(min(signs)*10**6),
                         max_signed_edge_ppm=up(max(signs)),
                         max_quartic_ppm=up(e4),max_sixth_ppm=up(e6),
                         max_extra_edge_ppm=up(maximum)))
    return data


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--write',action='store_true')
    dest=Path(__file__).with_name('reach.json')
    data=json.dumps(certificate(),indent=2)+'\n'
    print(data,end='')
    if p.parse_args().write:
        dest.write_text(data)
    elif data!=dest.read_text():
        raise ValueError('changed enclosure')
