"""Certificates for a single transition and for as many as nine transitions.

Work directly with rational versions of the printed 4.00 to 3.50 V markers.
The independent boxes overstate the simultaneous freedom of any physical run.
"""
import csv
from fractions import Fraction as F
from itertools import combinations
from typing import NamedTuple

from compare import PARENT, write_or_check

LEVELS=tuple(range(4000,3499,-50))
G0=F(1000,30)
GMIN=F(1000)*2/63


class Box(NamedTuple):
    l: F       # lower measured Y
    h: F       # upper measured Y
    a: F       # lower cumulative voltage integral
    b: F       # upper cumulative voltage integral
    u: F       # lower displacement regressor
    v: F       # upper displacement regressor


def check(b,msg):
    if not b:
        raise ValueError(msg)


def source(cell=53,n=24,stress=False,clock=False):
    if clock and stress:
        raise ValueError('quadrature stress is for metered data')
    name='stress' if stress else 'landmarks'
    marks={}
    with (PARENT/'contrast'/(name+'.csv')).open() as f:
        for r in csv.DictReader(f):
            k=int(r['cycle'])
            if int(r['cell'])!=cell or k not in (n-1,n):
                continue
            level=F(r['level'])*1000
            if level not in LEVELS:
                continue
            if stress:
                marks[k,level]=tuple(F(r[key]) for key in ('d_min','d_max','j_min','j_max'))
            else:
                y=F(r['h'])*(640 if cell>=53 else 720) if clock else F(r['d'])
                marks[k,level]=(y,y,F(r['j']),F(r['j']))
    check(len(marks)==22,'incomplete marker series')
    arr=[]
    for t in LEVELS:
        lo,hi,_,_=marks[n-1,t]
        l,h,a,b=marks[n,t]
        x,y=max(3500,t-50),min(4000,t+50)
        scale=F(t,1000*(y-x))
        u=scale*(marks[n-1,x][0]-marks[n-1,y][1])
        v=scale*(marks[n-1,x][1]-marks[n-1,y][0])
        arr.append(Box(lo-h,hi-l,a,b,u,v))
    check(all(x.b<y.a for x,y in zip(arr,arr[1:])),'marker order uncertainty')
    return arr


def enum_one(arr,gmin):
    """Lower bounds for each split, allowing an unknown nonnegative shift."""
    for start in (0,1):
        for m in range(1,len(arr)+1):
            state=[start if i<m else 1-start for i in range(len(arr))]
            bounds=[(F(0),-1,-1,'zero')]
            for i,j in combinations(range(len(arr)),2):
                if state[i]!=state[j]:
                    continue
                x,y=arr[i],arr[j]
                if not state[i]:
                    bounds.append((max(y.l-x.h,x.l-y.h),i,j,'off'))
                elif y.u>=x.v:
                    # Even the smallest admissible active rise is too large.
                    bounds.append((gmin*(y.a-x.b)-y.h+x.l,i,j,'on'))
            value,i,j,tag=max(bounds)
            yield start,m,value/2,i,j,tag


def witness(arr,g,start,m,e):
    """Return explicit independent-box endpoints for the lower-bound cost."""
    on=[i for i in range(len(arr)) if (i<m)==bool(start)]
    off=[i for i in range(len(arr)) if i not in on]
    check(on and off,'requires an interior transition')
    lo=max(arr[i].l-e-g*arr[i].b for i in on)
    hi=min(arr[i].h+e-g*arr[i].a for i in on)
    first=max(arr[i].l-e for i in off)
    last=min(arr[i].h+e for i in off)
    check(lo<=hi and first<=last,'intercept')
    intercept,plateau=(lo+hi)/2,(first+last)/2
    crossing=(plateau-intercept)/g
    check(arr[m-1].b<=crossing<=arr[m].a,'switch location')
    for i,row in enumerate(arr):
        active=i in on
        j=max(row.a,(row.l-e-intercept)/g) if active else row.a
        check(j<=row.b,'exposure')
        level=intercept+g*j if active else plateau
        y=max(row.l,min(row.h,level))
        check(abs(y-level)<=e,'marker')
        yield dict(index=i,state=int(active),J=float(j),level=float(level),
                   adjusted_y=float(y),residual=float(y-level),switch_Vh=float(crossing))


def nine(arr,g=GMIN):
    """Sharp 0–9 bound for these printed profiles, allowing g >= g_min.

    For E below the returned level, gaps 1..8 must each contain a switch.
    An unswitched late gap imposes incompatible lower and upper bounds on h.
    The construction at equality uses one switch in each gap except the sixth.
    """
    check(len(arr)==11 and all(x.l==x.h and x.a==x.b and x.u==x.v and
                               x.u>0 for x in arr),'central profiles only')
    dy=[b.l-a.l for a,b in zip(arr,arr[1:])]
    dt=[g*(b.a-a.a) for a,b in zip(arr,arr[1:])]
    dp=[b.u-a.u for a,b in zip(arr,arr[1:])]
    check(all(a>=0 for a in dp[:8]) and all(a<0 for a in dp[8:]),'slope signs')
    active=[a-b for a,b in zip(dt,dy)]
    e=min(active[:8])/2
    check(e>0 and 2*e==active[5] and min(dy)>2*e,'first eight')
    lower=min((a-2*e)/(-d) for a,d in zip(active[8:],dp[8:]))
    upper=max((a+2*e)/b.u for a,b in zip(dy[:9],arr[1:10]))
    check(lower>upper,'incompatible shifts')
    # With 10 switches, one per gap, use precisely measured rises.
    check(all(x>0 for x in active),'ten-switch realization')
    trial=[a.l for a in arr]
    trial[5]-=e
    trial[6]+=e
    s=0
    samples=[]
    for i,r in enumerate(arr):
        event=None
        if i:
            d=trial[i]-trial[i-1]
            if i==6:
                check(s and d==dt[i-1],'on gap 6')
            else:
                check(0<d<dt[i-1],'strict crossing')
                event=arr[i-1].a+(d if s else dt[i-1]-d)/g
                s=1-s
        samples.append(dict(index=i,state=s,J=float(r.a),level=float(trial[i]),
                            adjusted_y=float(r.l),residual=float(r.l-trial[i]),
                            switch_Vh=float(event) if event is not None else None))
    return e,lower,upper,samples


def verify(write=False):
    cuts=[]
    points=[]
    bounds=[]
    for name,stress,clock,g in [
            ('dose',False,False,G0),('minimum',False,False,GMIN),
            ('wide',True,False,GMIN),('clock',False,True,GMIN)]:
        arr=source(stress=stress,clock=clock)
        table=list(enum_one(arr,g))
        for s,m,c,i,j,tag in table:
            cuts.append(dict(test=name,initial=s,cut=m,bound=float(c),
                             first=i,last=j,kind=tag))
        start,m,e,*_=min(table,key=lambda row:row[2])
        for r in witness(arr,g,start,m,e):
            points.append(dict(test=name,k=1,**r))
        if name in ('minimum','clock'):
            e,lower,upper,samples=nine(arr,g)
            bounds.append(dict(test=name,cost=float(e),exact=str(e),
                               h_lower=float(lower),h_upper=float(upper)))
            for r in samples:
                points.append(dict(test=name,k=9,**r))
    write_or_check('cuts.csv',cuts,write)
    write_or_check('frontier.csv',bounds,write)
    write_or_check('solutions.csv',points,write)


if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--write',action='store_true')
    verify(p.parse_args().write)
