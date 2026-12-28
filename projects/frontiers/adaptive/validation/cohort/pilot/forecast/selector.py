"""Three readings on the 20-trace dictionary. No measured timing errors assumed.

Optional jitter treats the physical time within each interval as unknown, with
independent adversarial choices for each reading. Clock origin remains given.
"""
from fractions import Fraction as F
from itertools import combinations
from typing import NamedTuple

from archive import T, GRID, M
from prefix import at

SECOND = 4470*T
EARLY = 4650*T
LATE = 4800*T
GATE = 2055*M
TIMES = (0,SECOND,EARLY,LATE)


def envelope(curve,t,radius):
    if radius<0 or (t and t<radius) or t+radius>curve[-1][0]:
        raise ValueError('jitter outside trajectory')
    low,high = max(t-radius,0),t+radius
    values = [at(curve,low),at(curve,high)]
    values.extend(v for s,v in curve if low<s<high)
    return min(values),max(values)


def boxes(curves,mode='grid',jitter=0,first=None,times=TIMES):
    if mode=='index':
        if jitter or first or any(t%GRID for t in times):
            raise ValueError('unsupported index query')
        return {i:{t:(c[t//GRID][1],)*2 for t in times} for i,c in curves.items()}
    if mode!='grid':
        raise ValueError('mode')
    return {i:{t:envelope(c,t,jitter if t or first is None else first)
               for t in times} for i,c in curves.items()}


class Bound(NamedTuple):
    noise: F
    open: bool  # error must be strictly greater than this radius to confuse
    ids: tuple
    branch: int


def merge(a,b):
    return max(a[0],b[0]),min(a[1],b[1])


def floor(x,y,times):
    return max(F(0),*(F(lo-hi,2) for lo,hi in (merge(x[t],y[t]) for t in times)))


def branch(x,y,k):
    """Infimum independent noise radius for identical feasible responses."""
    v = floor(x,y,(0,SECOND,k))
    l,h = merge(x[SECOND],y[SECOND])
    if k==EARLY:
        return max(v,GATE-h),False
    if k==LATE:
        return max(v,l-GATE),v<=l-GATE
    raise ValueError('unknown branch')


def events(bounds):
    for i,j in combinations(bounds,2):
        x,y=bounds[i],bounds[j]
        for t in (EARLY,LATE):
            yield Bound(*branch(x,y,t),(i,j),t)


def half(durations,ids):
    i,j=ids
    return F(abs(durations[i]-durations[j]),2)


def critical(bounds,durations,goal=60*T):
    return min(ev for ev in events(bounds) if half(durations,ev.ids)>goal)


def ambiguity(bounds,durations,e):
    return max((half(durations,z.ids) for z in events(bounds)
                if z.noise<e or (e==z.noise and not z.open)),default=F(0))


def observe(bounds, durations, e, read, goal=60*T):
    """Return slots, IDs and a midpoint only if a 2*goal interval survived.

    read(t) must provide an integer or rational in 0.1 mV units at tick t.
    An out-of-range observation or overly broad interval gives no forecast.
    A surviving ID set is not a demonstration of dictionary completeness.
    """
    if min(e,goal)<0 or not bounds or set(bounds)!=set(durations):
        raise ValueError('configuration')
    ids = tuple(bounds)
    slots = []
    for k in range(3):
        t = (0,SECOND)[k] if k<2 else (EARLY if value>=GATE else LATE)
        slots.append(t)
        value = read(t)
        if type(value) not in (int,F):
            raise ValueError('exact reading required')
        ids = tuple(i for i in ids if bounds[i][t][0]-e<=value<=bounds[i][t][1]+e)
        if not ids:
            return tuple(slots),ids,None
    lo = min(durations[i] for i in ids)
    hi = max(durations[i] for i in ids)
    return tuple(slots),ids,(F(lo+hi,2) if hi-lo<=2*goal else None)
