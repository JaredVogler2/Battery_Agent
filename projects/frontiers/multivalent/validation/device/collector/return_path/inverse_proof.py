"""Exact rational certificate for the fitted inverse in path_model.py.

Covers the entire continuous coefficient box. No training mesh is used.
"""
from math import comb, lcm
from fractions import Fraction as F
from collections import defaultdict
import json
import argparse
from pathlib import Path
from path_model import COEF, ORDER

HERE=Path(__file__).resolve().parent
AA=F(7,10)
BB=F(3,50)
ZERO=F(0)
ONE={(0,0):F(1)}
A={(1,0):AA}
B={(0,1):BB}


def scale(c,p):
    return {k:c*v for k,v in p.items() if v}


def add(*terms):
    r=defaultdict(F)
    for p in terms:
        for k,v in p.items():
            r[k]+=v
    return dict(r)


def mul(*terms):
    p=terms[0]
    for q in terms[1:]:
        h=defaultdict(F)
        for (i,j),v in p.items():
            for (m,n),w in q.items():
                h[i+m,j+n]+=v*w
        p=dict(h)
    return p


def coefficients():
    q=[ONE]
    squares=[]
    for n in range(ORDER):
        cube=add(*(mul(q[i],squares[n-1-i]) for i in range(n)))
        q.append(scale(F(1,(2*n+2)*(2*n+3)),add(mul(A,q[n]),mul(B,cube))))
        squares.append(add(*(mul(q[i],q[n-i]) for i in range(n+1))))
    return q


def polynomial():
    """Residual times y(1) H² as a tensor of ordinary powers in z, a/.7, b/.06."""
    q=coefficients()
    y=add(*q)
    H=add(*(scale(F(1,2*j+2),v) for j,v in enumerate(q)))
    U=add(*(scale((F(1,2)-F(3,4)**(2*j+2)+F(1,4)**(2*j+2))/(2*j+2),v)
            for j,v in enumerate(q)))
    H2=mul(H,H)
    P=scale(2,mul(B,H2))
    basis=(mul(U,H),mul(P,H2),mul(U,U),mul(P,U,H),mul(P,P,H2))
    features=[mul(y,f) for f in basis]
    # The coefficient of z^0 follows exactly from unit mean over s.
    vals=[{}]
    for i in range(1,ORDER+1):
        actual=mul(H2,add(*(scale(F((2*j+1)*comb(2*j,2*i),4**j),q[j])
                           for j in range(i,ORDER+1))))
        if i<=len(COEF):
            actual=add(actual,*(scale(F(-c,10**6),f) for c,f in zip(COEF[i-1],features)))
        vals.append(actual)
    vals[0]=add(*(scale(F(-1,2*i+1),p) for i,p in enumerate(vals) if i))
    return vals


def hull(vals,degree=16):
    """Exact tensor Bernstein coefficients after discarding tiny high powers."""
    tail=ZERO
    keep={}
    for i,row in enumerate(vals):
        for (j,k),v in row.items():
            if j+2*k<=degree:
                if v:
                    keep[i,j,k]=v
            else:
                tail+=abs(v)
    den=lcm(*(w.denominator for w in keep.values()))
    P={q:int(v*den) for q,v in keep.items()}
    for idx,d in enumerate((ORDER,degree,degree//2)):
        div=lcm(*(comb(d,i) for i in range(d+1)))
        den*=div
        z=defaultdict(int)
        for key,val in P.items():
            n=key[idx]
            v=val*(div//comb(d,n))
            for k in range(n,d+1):
                z[key[:idx]+(k,)+key[idx+1:]]+=v*comb(k,n)
        P=dict(z)
    return F(max(map(abs,P.values())),den),tail


def certificate():
    # The undisplayed Taylor terms have q_n <= 8^-n by induction.
    n=ORDER+1
    tail=F(1,8)**n*F(8,7)
    derivative=tail*(2*n+1+F(2,7))
    assert derivative<1.e-9
    assert AA/8<=F(6,64) and BB/2<=F(4,64)
    norm,discard=hull(polynomial())
    # y(1)>=1 and H>=1/2. See METHODS.md for the truncation perturbation.
    bound=4*(norm+discard)+F(1,10**8)
    return dict(order=ORDER,max_a=str(AA),max_b=str(BB),weighted_degree=16,
                derivative_tail=float(derivative),numerator_hull=float(norm),
                discarded=float(discard),profile_ppm=float(bound*10**6))


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--write',action='store_true')
    data=json.dumps(certificate(),indent=2)+'\n'
    print(data,end='')
    dest=HERE/'inverse.json'
    if p.parse_args().write:
        dest.write_text(data)
    elif dest.read_text()!=data:
        raise ValueError('changed inverse proof')
