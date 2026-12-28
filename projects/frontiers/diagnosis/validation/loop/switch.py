"""Sharp error for an on/off shunt seen at discrete discharge markers.

Within each mark interval count no more than two transitions. The free
intercept cancels and the remaining scalar displacement fits an upper envelope
of lines. No switch-time grid or amplitude interpolation across markers.
"""
from itertools import combinations_with_replacement
from math import isfinite, inf
from typing import NamedTuple


class Cost(NamedTuple):
    error: float
    coefficient: float
    states: tuple
    events: tuple
    levels: tuple
    transitions: tuple


def minimum(lines, low=-inf, high=inf):
    """Minimize max(0, a*x+b for a,b in lines) on [low,high]."""
    if low>high or low==inf or high==-inf:
        raise ValueError('bounds')
    intercept={0.:0.}
    for a,b in lines:
        intercept[a]=max(b,intercept.get(a,-inf))
    # Hull lists the newly dominating line and its leftmost active point.
    hull=[]
    for a,b in sorted(intercept.items()):
        while hull:
            start=(hull[-1][1]-b)/(a-hull[-1][0])
            if start>hull[-1][2]:
                break
            hull.pop()
        hull.append((a,b,start if hull else -inf))
    # Include the previous right endpoint for a zero-slope first line.
    i=next(i for i,(a,_,_) in enumerate(hull) if a>=0)
    x=hull[i][2]
    if x==-inf:
        x=hull[1][2] if len(hull)>1 else 0.
    x=max(low,min(high,x))
    return max(a*x+b for a,b in intercept.items()),x


def paths(n, count):
    """All endpoint states and transitions with exactly count <= 2*n."""
    for locs in combinations_with_replacement(range(n),count):
        if any(a==c for a,c in zip(locs,locs[2:])):
            continue
        events=tuple(locs.count(i) for i in range(n))
        for s in (0,1):
            states=[s]
            for k in events:
                states.append(states[-1]^(k%2))
            yield tuple(states),events


def limits(ts,states,events):
    lo=[0.]
    hi=[0.]
    for a,b,s,k in zip(ts,ts[1:],states,events):
        lo.append(lo[-1]+(0. if k else s*(b-a)))
        hi.append(hi[-1]+(b-a if k else s*(b-a)))
    return lo,hi


def fit(ts,y,p,states,events,mode='none',cap=inf,radii=None):
    """Exact minimax for one event word, central exposures, additive y radii."""
    if (len(ts)<2 or len(y)!=len(ts) or len(p)!=len(ts) or
            len(events)+1!=len(ts) or len(states)!=len(ts) or
            any(b<=a for a,b in zip(ts,ts[1:])) or cap<0 or
            any(s not in (0,1) for s in states) or
            any(k not in (0,1,2) or (a^b)!=k%2 for a,b,k in zip(states,states[1:],events))):
        raise ValueError('invalid path')
    if radii is None:
        radii=[0.]*len(ts)
    if (len(radii)!=len(ts) or any(e<0 for e in radii)
            or not all(isfinite(x) for v in (ts,y,p,radii) for x in v)):
        raise ValueError('invalid observations')
    L,U=limits(ts,states,events)
    if mode=='none':
        coeff=[0.]*len(ts)
        bounds=(0.,0.)
    elif mode=='static':
        coeff=p
        bounds=(-cap,cap)
    elif mode=='active':
        coeff=[s*x for s,x in zip(states,p)]
        bounds=(0.,cap)
    else:
        raise ValueError(mode)

    def constraints():
        for k in range(1,len(ts)):
            for i in range(k):
                a=coeff[k]-coeff[i]
                delta=y[k]-y[i]
                e=radii[k]+radii[i]
                yield -a,delta-(U[k]-U[i])-e
                yield a,(L[k]-L[i])-delta-e

    twice,r=minimum(constraints(),*bounds)
    error=twice/2
    # Smallest accessible level at each marker satisfying all lower limits.
    levels=[]
    for k in range(len(ts)):
        levels.append(max(obs-r*q-error-e+
                          (L[k]-L[i] if i<=k else U[k]-U[i])
                          for i,(obs,q,e) in enumerate(zip(y,coeff,radii))))
    switches=[]
    for a,b,x,z,s,k in zip(ts,ts[1:],levels,levels[1:],states,events):
        run=z-x
        if k:
            delay=run if s else b-a-run
            if k==1:
                switches.append(a+delay)
            else:
                switches.extend([a+delay/2,b-delay/2])
    return Cost(error,r,states,events,tuple(levels),tuple(switches))


def best(ts,y,p,count,mode='none',cap=inf,radii=None):
    """Exactly count transitions in the closed model, endpoints included."""
    if count<0 or count>2*(len(ts)-1):
        raise ValueError('count')
    return min(fit(ts,y,p,s,k,mode,cap,radii)
               for s,k in paths(len(ts)-1,count))


def straight(fraction,total,k):
    """Continuous exact target y(x)=fraction*x, arbitrary intercept."""
    if not 0<=fraction<=1 or k<0 or total<0:
        raise ValueError('invalid continuous clock')
    a=min(fraction,1-fraction)
    n=k+1
    if not a:
        return 0.
    return total/(2*(((n+1)//2)/a+(n//2)/(1-a)))
