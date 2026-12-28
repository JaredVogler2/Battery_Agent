"""Affine controls and lower prices when arbitrary real command ages are allowed."""
from itertools import product
from steps import a,b,d,D,K,A,B,j,rho,S,inverse_s,check
from span_lower import Line


def compose(l,r):
    return Line(l.m*r.m,l.m*r.h+l.h)


def invert(h):
    return Line(1/h.m,-h.h/h.m)


def power(h,k):
    value=Line(1,0)
    for _ in range(k):
        value=compose(h,value)
    return value


def right(h):
    return Line(1-(1-B)*h.m,-(1-B)*(h.h+D)-j)


def left(h):
    return Line(h.m-(1-A),h.h+j+(1-A)*D)


def sweep(h):
    return compose(invert(right(h)),left(h))


def lower_layers(counts):
    steps=[Line(1,-d)]
    for k in reversed(counts):
        f=steps[0]
        g=compose(f,power(sweep(f),k))
        steps.insert(0,g)
    return tuple(steps)


def partitions(n=5):
    for split in product((False,True),repeat=n-1):
        out=[1]
        for mark in split:
            if mark:
                out.append(1)
            else:
                out[-1]+=1
        yield tuple(out)


def cap(first,k):
    w=sweep(first)
    return right(first)(power(invert(w),k-1)(first.inverse(a)))


def prices(counts):
    layers=lower_layers(counts)
    if layers[0](b)>a:
        return None
    costs=[h(b) for h in layers[1:]]
    q=[left(h)(b) for h in layers[1:]]
    q[0]=cap(layers[1],counts[0])
    gaps=[p+j+rho+inverse_s(A*m+j-x)
          for m,x,p in zip(costs,q,q[1:])]
    return layers,costs,q,gaps



def restriction(counts):
    """Lower bound for every ordered grouping in the stated certificate class."""
    layers=lower_layers(counts)
    for i,(k,child) in enumerate(zip(counts,layers[1:])):
        f=sweep(child)
        check(child.m>=1 and left(child).m>0 and right(child).m>0 and f.m>1,'slopes')
        for y in (a+d,b):
            check(child(y)<=y-d and left(child)(y)<=right(child)(y),'order')
        if i or layers[0](b)>a:
            check(a+d<power(f,k)(b)<b and layers[i](b)>a,'active pullback')
    out=prices(counts)
    if out is None:
        return None
    _,m,q,g=out
    l0=layers[1]
    check(m[0]>a and all(gap>0 for gap in g),'nontrivial')
    cut=l0.inverse(a)
    for _ in range(counts[0]-1):
        cut=sweep(l0).inverse(cut)
    check(a+d<cut<b and right(l0)(cut)==q[0],'first cap')
    # In all four-group cases every reference price is on the steeper arm.
    check(all(A*m[i]+j>=q[i] for i in range(1,len(g))),'internal prices')
    if A*m[0]+j>=q[0]:
        return sum(g)
    # In the five-group case discard the entire nonnegative increment to
    # the first silence price. Bound the resulting uncancelled q1 increment.
    check(counts==(1,1,1,1,1),'exceptional partition')
    return sum(g)-A/(1-A)*(right(layers[2])(b)-q[1])


PATTERN=(2,1,1,1)


def optimum():
    """Continuous leading times and a direct certificate on the active domain."""
    layers,m,q,gaps=prices(PATTERN)
    cost=restriction(PATTERN)
    check(cost==sum(gaps),'sharpness')
    for counts in partitions():
        if counts!=PATTERN:
            result=restriction(counts)
            check(result is None or result>15907,'other groupings')
    for i,h in enumerate(layers[1:]):
        check(h.m>0,'increasing')
        for y in (a+d,b):
            x=left(h)(y)
            check(0<x<=right(h)(y)<K-j,'report')
            if i<len(gaps):
                s=gaps[i]-left(layers[i+2])(y)-j-rho
                check(s>0,'positive horizon')
                if i>0:
                    check(x>=S(h(y),s),'silence')
    h=layers[1]
    mid=right(h).inverse(q[0])
    small=right(h)(h.inverse(a))
    for y,x in [(b,q[0]),(mid,small)]:
        s=gaps[0]-left(layers[2])(y)-j-rho
        check(max(left(h)(y),S(h(y),s))<=x<=right(h)(y),'first coverage')
    check(q[0]>small>0 and a+d<mid<b,'initial order')
    return layers,(q[0],small),tuple(gaps)


if __name__=='__main__':
    for counts in partitions():
        x=restriction(counts)
        print(counts,'insufficient' if x is None else float(x/60))
    l,q,g=optimum()
    print('initial ages',list(map(float,(K-q[0],K-q[1]))))
    print('gaps',list(map(float,g)))
    print('minutes',sum(g)/60)
