"""One-edge current collection with a distributed linear reaction.

s increases from free edge to bus, normalized to [0,1]. A layer is
(cost, A = length^2 * sheet resistance / reaction area resistance).
"""
from math import atanh,fsum,inf,isfinite,sqrt,tanh,cosh,sinh
from typing import NamedTuple


class Layer(NamedTuple):
    cost:float
    a:float


class Zone(NamedTuple):
    length:float
    film:Layer


class Optimum(NamedTuple):
    price:float
    lower:float
    design:tuple


def uniform(a):
    """Peak divided by face mean for constant A."""
    if a<0 or not isfinite(a):
        raise ValueError('nonnegative finite A required')
    return sqrt(a)/tanh(sqrt(a)) if a else 1.


def transfer(y,a,length):
    """Advance I/I' for I''=a I, allowing a downward jump in conductance."""
    if a==0:
        return y+length
    k=sqrt(a)
    t=tanh(k*length)
    return (y+t/k)/(1+k*y*t)


def peak(zones):
    y=0.
    if not zones or abs(fsum(z.length for z in zones)-1)>1e-8:
        raise ValueError('invalid length')
    for length,(_,a) in zones:
        if min(a,length)<0 or not isfinite(a+length):
            raise ValueError('invalid layer')
        y=transfer(y,a,length)
    return 1/y


def local(zones,positions):
    """Return source density J/mean and longitudinal current I/(mean * length)."""
    if any(s<0 or s>1 for s in positions):
        raise ValueError('position outside [0,1]')
    def advance(s):
        i,j=0.,1.
        for length,(_,a) in zones:
            h=min(length,s)
            k=sqrt(a)
            if not k:
                i,j=i+h*j,j
            else:
                c,t=cosh(h*k),sinh(h*k)
                i,j=c*i+t*j/k,c*j+t*k*i
            s-=h
            if s<=0:
                break
        return j,i
    _,den=advance(1.)
    return [(v/den,i/den) for v,i in map(advance,positions)]


def cost(zones):
    return fsum(z.length*z.film.cost for z in zones)


def length(a,u,v):
    """Elapsed normalized length to raise y from u to v under constant A."""
    if a==0:
        return v-u
    k=sqrt(a)
    if v*k>=1:
        return inf
    return (atanh(k*v)-atanh(k*u))/k


def envelope(layers,target,price):
    """Minimum path integral to reach target, pricing normalized length at price."""
    if target<=0 or price<=-min(x.cost for x in layers):
        raise ValueError('bad target or price')
    pts={0.,target}
    for i,(m,a) in enumerate(layers):
        if a and 1/sqrt(a)<target:
            pts.add(1/sqrt(a))
        for n,b in layers[i+1:]:
            den=(n+price)*a-(m+price)*b
            if den and 0<(n-m)/den<target*target:
                pts.add(sqrt((n-m)/den))
    ordered=sorted(pts)
    zones=[]
    for u,v in zip(ordered,ordered[1:]):
        t=((u+v)/2)**2
        def key(z):
            return (z.cost+price)/(1-z.a*t) if z.a*t<1 else inf
        chosen=min(layers,key=key)
        ell=length(chosen.a,u,v)
        if not isfinite(ell):
            raise ValueError('unreachable interval')
        if zones and zones[-1].film==chosen:
            ell+=zones.pop().length
        zones.append(Zone(ell,chosen))
    return tuple(zones)


def minimum(layers,target):
    """Minimize mean cost subject to peak <= 1/target, allowing any switching.

    The pointwise lower bound is valid for backward as well as forward y.
    Returns a constructive design and matching lower certificate.
    """
    if (not layers or not 0<target<=1 or any(not isfinite(x.cost+x.a)
            or min(x.cost,x.a)<0 for x in layers)):
        raise ValueError('invalid menu or utilization')
    layers=sorted(layers)
    light=layers[0]
    fast=min(layers,key=lambda z:z.a)
    if uniform(light.a)*target<=1.:
        return Optimum(-light.cost,light.cost,(Zone(1.,light),))
    if target==1/uniform(fast.a):
        return Optimum(inf,fast.cost,(Zone(1.,fast),))
    if uniform(fast.a)*target>1.:
        return None
    lo=-light.cost
    hi=max(x.cost for x in layers)+1.
    for _ in range(100):
        zones=envelope(layers,target,hi)
        if fsum(x.length for x in zones)<=1:
            break
        hi*=2
    else:
        raise ArithmeticError('degenerate threshold')
    for _ in range(70):
        mid=(lo+hi)/2
        if mid==hi or mid==lo:
            break
        z=envelope(layers,target,mid)
        if fsum(x.length for x in z)>1:
            lo=mid
        else:
            hi,zones=mid,z
    elapsed=fsum(z.length for z in zones)
    lower=cost(zones)+hi*(elapsed-1)
    # Add any minute remaining length at the higher-conductance end.
    design=zones[:-1]+(Zone(zones[-1].length+1-elapsed,zones[-1].film),)
    if abs(cost(design)-lower)>1e-6 or peak(design)*target>1+1e-8:
        raise ArithmeticError('certificate mismatch')
    return Optimum(hi,lower,design)


def smooth(a):
    """Sharp relaxed minimum of peak at fixed mean conductance."""
    if a<0:
        raise ValueError('invalid mean conductance')
    return 1.+3*a/(12+a) if a<=6 else 2*(a/6)**(1/3)


def invert_cap(target):
    """Largest constant-layer A satisfying the requested utilization."""
    if not 0<target<=1:
        raise ValueError('invalid target')
    lo,hi=0.,1./target**2
    for _ in range(85):
        mid=(lo+hi)/2
        if uniform(mid)*target<=1.:
            lo=mid
        else:
            hi=mid
    return lo
