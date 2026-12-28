"""Independent F20 check. Rational charge units of 1/7200 Ah, seconds, no project imports.

Check feasibility of the integer commands, the two clock lower bounds in the
restricted certificate class and sensitivity to assumed specimen mismatch.
"""
import csv
from collections import defaultdict
from fractions import Fraction as F
from math import ceil, floor
from pathlib import Path


A, B, D, j = F(1250,1683), F(1250,1717), 144, 60
a, b = 7200*F(3809773,8500000), 7200*F('.968788')
d = 7200*F('.036')
policy = (Path(__file__).resolve().parents[2] / 'projects/frontiers/adaptive/'
          'validation/cohort/span/clock/policy.csv')


def x(v,y):
    return y-j-(1-B)*(v+D)


def ylead(v,y):
    return v+j-(1-A)*(y-D)


def theta(z):
    return max(z,z/(1-A))


def pieces(n):
    if not n:
        yield ()
    for k in range(1,n+1):
        for tail in pieces(n-k):
            yield (k,)+tail


def batch_count(w,integer=True):
    # Sweep from the highest required pair DOWN, choosing the smallest eligible lead.
    v = b-w
    assert w>D+60 and A*D<=2*j and (1-A)*b+w-(1-A)*D-2*j<a
    for n in range(1,500):
        q = ylead(v,v+w)
        if integer:
            q = ceil(q)
        if q>x(v,v+w):
            return None
        v = (q+j+(1-B)*D-w)/B
        if v<=a:
            return n
    raise ValueError('loop bound')


def prices(groups,w):
    # Inverse orientation to the manuscript. With incoming lower v, a child
    # can handle an upper endpoint G(v)=c*v+h at most in the relaxed game.
    c,h = F(1),w
    stages = []
    children = []
    for k in reversed(groups):
        v = (b-h)/c
        lead,cap = ylead(v,b),x(v,b)
        r,t = c-(1-B),1-(1-A)*c
        assert 0<r<t<=1 and cap>=lead
        # Increasing v, one lead extends the covered boundary to slope r/t.
        fac,off = r/t,(x(0,h)-ylead(0,h))/t
        def grow(low,count):
            for _ in range(count):
                low = fac*low+off
            return low
        lo = grow(a,k-1)
        upper = x(lo,c*lo+h)
        stages.append((v,lead,cap,upper))
        children.insert(0,(c,h,lo))
        c,h = c*fac**k,h+c*grow(0,k)
    reach=c*a+h
    if reach<b:
        return reach,None
    stages.reverse()
    assert all(item[0]>a for item in stages)
    leads=[s[1] for s in stages]
    leads[0]=stages[0][3]
    margins=[A*v+j-q for (v,_,_,_),q in zip(stages,leads)]
    assert all(z>=0 for z in margins[1:-1])
    gaps=[p+120+theta(z) for p,z in zip(leads[1:],margins)]
    span=sum(gaps)
    if groups==(2,1,1,1) and w==d:
        # Verify continuous leads at both singleton extrema and both pair cuts.
        def lead(i,y):
            sl,c0,_=children[i]
            return ylead((y-c0)/sl,y)
        for i,(sl,c0,low) in enumerate(children):
            for y in ((a+w,b) if i else (sl*low+c0,b)):
                v=(y-c0)/sl
                q=lead(i,y) if i else (leads[0] if y==b else x(a,sl*a+c0))
                s=w-D if i==3 else gaps[i]-120-lead(i+1,y)
                assert s>0 and 0<q<19800-j
                assert max(ylead(v,y),A*v+j-(1-A)*s)<=q<=x(v,y)
    if margins[0]<0:
        assert groups==(1,)*5
        span-=A*(stages[1][2]-leads[1])/(1-A)
    return reach,span


def continuous():
    costs={g:t for g in pieces(5) if (t:=prices(g,d)[1]) is not None}
    assert len(costs)==5 and min(costs,key=costs.get)==(2,1,1,1)
    assert sorted(costs.values())[1]>15907
    assert 15823<min(costs.values())<15824
    print('Lowest continuous price, min', float(min(costs.values())/60))
    four=prices((1,)*4,d)[0]
    assert four<b
    print('Four serial upper edge vs required, mAh',float(four/7200*1000),float(b/7200*1000))


def integers():
    # Free-feedback lower bounds by lead expiration times. Check the command
    # table against these minima, including each silent deadline separately.
    data=list(csv.DictReader(policy.read_text().splitlines()))
    edges=[(F(r['lo_exclusive']),F(r['hi_inclusive'])) for r in data]
    assert edges[0][0]==a+d and edges[-1][1]==b
    assert all(l<h and (not i or edges[i-1][1]==l) for i,(l,h) in enumerate(edges))
    L=[]  # (left edge of step, required incoming lower endpoint, lead)
    for (l,h),r in zip(edges,data):
        p=19800-int(r['age3_s'])
        assert ceil(ylead(h-d,h))==p and p-1<=ylead(l-d,l) and p<=x(l-d,l)
        m=max(a,(p+j+(1-B)*D-d)/B)
        assert m==F(r['min3']) and m<=l-d
        L.append((l,m,p))
    def check(commands):
        assert all(0<q<19800-j and a<=m<=l-d for l,m,q in commands)
        assert all(m<=n and q<=r for (_,m,q),(_,n,r) in zip(commands,commands[1:]))
    check(L)
    tailmin=L[-1][1:]
    choices={}
    for stage,gap in ((2,5295),(1,5371),(0,5241)):
        waiting=defaultdict(lambda:a)
        prev=0
        lead=0
        inherited=a
        nxt=[]
        ranges=[]
        for (lo,m,nextlead),r in zip(L,data):
            if m>a:
                left,right=ceil(ylead(m,lo)),floor(x(m,lo))
                lead=max(lead,left)
                assert lead<=right
                start=nextlead+120+theta(A*m+j-lead)
                ranges.append((left,right,m))
                # Too-large leads force inheritance at and after right+1.
                waiting[right+1]=max(waiting[right+1],m)
                if stage==0:
                    assert any(left<=q<=right and nextlead+120+theta(A*m+j-q)<=gap
                               for q in (4599,3618))
                    continue
                assert start<=gap
                for t in range(prev+1,lead+1):
                    inherited=max(inherited,waiting[t])
                prev=lead
            if stage:
                q=19800-int(r[f'age{stage}_s'])
                assert (not lead or q==lead) and inherited==F(r[f'min{stage}'])<=lo-d
                nxt.append((lo,inherited,q))
        if not stage:
            small=min(h for l,h,m in ranges)
            large=min(h for l,h,m in ranges if l>small)
            assert (large,small)==(4599,3618)
            break
        choices[stage]={}
        for t in range(lead,1+floor(x(L[-1][1],b))):
            inherited=max(inherited,waiting[t])
            choices[stage][t]=inherited
        L=nxt
        check(L)
    m3,p3=tailmin
    def lower():
        for p1,m1 in choices[1].items():
            first=p1+120+ceil(theta(A*m1+j-large))
            for p2,m2 in choices[2].items():
                second=p2+120+ceil(theta(A*m2+j-p1))
                last=p3+120+ceil(theta(A*m3+j-p2))
                yield first+second+last,first,second,last,p1,p2,p3
    result=sorted(lower())
    assert result[0]==(15907,5241,5371,5295,4859,4977,5019) and result[1][0]>15907
    print('Rows, price candidates, best tuple',len(data),len(result),result[0])


def sensitivity():
    def width(u):
        return (100-2*F(u))*F('7.2')
    for s,counts in [('31.973449',(49,49)), ('31.973450',(50,49)),
                     ('32',(50,49)), ('32.027810',(50,50)), ('32.027811',(51,50)),
                     ('32.20',(54,53)), ('33.15',(94,92)), ('33.60',(198,176))]:
        w=width(s)
        assert counts==(batch_count(w),batch_count(w,False))
        print('mismatch mAh, common integer, common real',s,*counts)
    assert all(prices(g,width('32.20'))[0]<b for g in pieces(5) if len(g)<=4)
    assert prices((1,)*5,width('33.147277'))[0]>=b>prices((1,)*5,width('33.147278'))[0]
    p=5043
    w=((A-B)*p+(A+B)*j+B+(A+B-2*A*B)*D)/(A+B-A*B)
    assert x(a,a+w)<p and p-1<ylead(b-w,b)<=p and batch_count(w)==228
    print('Last feasible integer-clock mismatch, mAh',float((720-w)/F('14.4')))


if __name__=='__main__':
    continuous()
    integers()
    sensitivity()
