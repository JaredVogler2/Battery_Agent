"""Whole-second moving deadlines for five Li-S recovery assays.

All times use seconds. Charge-like variables use units of 1/7200 Ah, so that
the unit slope remains one. We work on (a+d, b] and cover each entire interval,
including arbitrary real-valued continuous observations and error values.
"""
from bisect import bisect_left
from fractions import Fraction as F
from functools import lru_cache
from math import ceil, floor
from pathlib import Path
import sys
from typing import NamedTuple

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
import span_lower as c

A,B=c.A,c.B
a,b,d,D,K=(7200*z for z in (c.a,c.b,c.d,c.D,c.K))
j=rho=F(60)
u=F('.032')*7200
eta=F(30)
GAPS=(5241,5371,5295)


def check(ok,why):
    if not ok:
        raise ValueError(why)


def X(l,y):
    return y-(1-B)*(l+D)-j


def Y(l,y):
    return l-(1-A)*(y-D)+j


def S(l,s):
    return A*l+j-s+A*max(0,s)


def inverse_s(z):
    return z/(1-A) if z>=0 else z


class Step(NamedTuple):
    left:F
    right:F
    need:F
    lead:int


def last():
    """Exact breakpoints. Last lead p must protect the largest possible y."""
    lo=a+d
    p=ceil(Y(a,lo))
    while lo<b:
        hi=min(b,(p+d-j-(1-A)*D)/A)
        w=(p+j+(1-B)*(D-d))/B
        if hi>lo:
            check(p>=Y(hi-d,hi) and p<=X(lo-d,lo),'last lead')
            yield Step(lo,hi,max(a,w-d),p)
        lo=max(lo,hi)
        p+=1


def restrictions(table,gap):
    """Each row gives the interval of integer leads protecting a whole step."""
    for lo,hi,m,p in table:
        if m==a:
            continue
        left=Y(m,lo)
        if gap is not None:
            left=max(left,S(m,gap-p-j-rho))
        yield Step(lo,hi,m,p),ceil(left),floor(X(m,lo))


def stage(child,gap):
    """Smallest monotone lead protecting the current top step, preserving
    an incoming lower endpoint high enough to handle uncovered steps below.
    """
    # Lower edge of every active lead interval exceeds 1800 in this study.
    q=1800
    # Stack keeps rightmost (largest m) at or below each earlier allowance.
    edge=[]
    value=[]
    for lo,hi,m,p in child:
        if m>a:
            limit=Y(m,lo)
            if gap is not None:
                limit=max(limit,S(m,gap-p-j-rho))
            q=max(q,ceil(limit))
            right=floor(X(m,lo))
            check(q<=right,'top step uncovered')
            while edge and edge[-1]>=right:
                edge.pop()
                value.pop()
            edge.append(right)
            value.append(m)
        k=bisect_left(edge,q)
        yield Step(lo,hi,value[k-1] if k else a,q)


def stab(child,gap):
    """Integer interval stabbing for the two simultaneous commitments."""
    commands=[]
    for l,h in sorted(((l,h) for _,l,h in restrictions(child,gap)),key=lambda x:x[1]):
        if l>h:
            return ()
        if not commands or commands[-1]<l:
            commands.append(h)
    return tuple(reversed(commands))


def check_stage(table):
    last=a+d
    cost=a
    lead=0
    for lo,hi,m,q in table:
        check(lo==last and lo<hi and cost<=m<=lo-d and lead<=q<K-j,'step order')
        last,cost,lead=hi,m,q
    check(last==b,'coverage')


@lru_cache(None)
def program(gaps=GAPS):
    """Tuple of first commands then tables for three sequential actions.

    gaps=None is the free-feedback relaxation with silence constraints removed.
    """
    check(d>D+2*eta,'clock precision')
    p0,p1,p2=(None,None,None) if gaps is None else gaps
    t3=tuple(last())
    t2=tuple(stage(t3,p2))
    t1=tuple(stage(t2,p1))
    for t in (t1,t2,t3):
        check_stage(t)
    first=stab(t1,p0)
    check(len(first)==2 and K>first[0]+j and first[1]>0,'first coverage')
    return first,t1,t2,t3


def query(table,y):
    if not a+d<y<=b:
        raise ValueError('inactive upper endpoint')
    return table[bisect_left(table,y,key=lambda row:row.right)]


def limits(child,minimum):
    m=a
    rows=sorted((h,row.need) for row,_,h in restrictions(child,None))
    k=0
    for q in range(minimum,1+floor(X(child[-1].need,b))):
        while k<len(rows) and rows[k][0]<q:
            m=max(m,rows[k][1])
            k+=1
        yield q,m


def cap(t1):
    """Largest possible higher lead of the first pair under free feedback."""
    intervals=[(l,h) for _,l,h in restrictions(t1,None)]
    small=min(h for l,h in intervals)
    large=min(h for l,h in intervals if l>small)
    return large,small


def lower_prices():
    """Universal lower bound within the certificate family in proof.md."""
    first,t1,t2,t3=program(None)
    p0,_=cap(t1)
    check(p0==first[0],'greedy bound')
    # A possible gap at the upper endpoint is bounded below by next_p plus
    # price. All quantities except the upper endpoint values are now scalar.
    def price(m,q):
        return int(j+rho)+ceil(inverse_s(A*m+j-q))
    p3=t3[-1].lead
    m3=t3[-1].need
    first_options=[(p, p+price(m,p0)) for p,m in limits(t2,t1[-1].lead)]
    for p2,m2 in limits(t3,t2[-1].lead):
        g2=p3+price(m3,p2)
        for p1,g0 in first_options:
            g1=p2+price(m2,p1)
            yield g0+g1+g2,g0,g1,g2,p1,p2,p3


if __name__=='__main__':
    for gaps in (None,GAPS):
        first,*t=program(gaps)
        print(gaps,first)
        print(len(t[0]),[(float(v[-1].need),v[-1].lead) for v in t])
    cases=list(lower_prices())
    print(len(cases),min(cases))
