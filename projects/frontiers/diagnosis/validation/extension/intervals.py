"""Sharp checkpoint compatibility for a nonnegative scalar load.

Units are mAh, V h and mS, or mAh and an exposure already multiplied by
nominal mS when testing a dimensionless schedule multiplier. The finite-loss
form uses an explicit per-period sink budget in mAh.
"""
from dataclasses import dataclass
from math import inf,isfinite,fsum


@dataclass(frozen=True)
class Step:
    low:float
    high:float
    vmin:float
    vmax:float
    sink:float
    hours:float

    def __post_init__(self):
        if not all(isfinite(x) for x in vars(self).values()):
            raise ValueError('nonfinite input')
        if not (self.low<=self.high and 0<=self.vmin<=self.vmax and
                self.sink>=0 and self.hours>=0):
            raise ValueError('invalid charge, exposure or duration')


def combine(steps):
    steps=tuple(steps)
    if not steps:
        raise ValueError('empty history')
    return Step(*(fsum(getattr(r,k) for r in steps) for k in Step.__annotations__))


def update(state,x,g,capacity,limited=False):
    """One causal step for a fixed candidate g. None flags an empty set."""
    if g<0 or capacity<=0:
        raise ValueError('invalid conductance or capacity')
    if state is None:
        return None
    a,b=state
    if not 0<=a<=b<=capacity:
        raise ValueError('bad inventory')
    low=max(0.,a+x.low-g*x.vmax-x.sink) if limited else 0.
    high=min(capacity,b+x.high-g*x.vmin)
    return (low,high) if low<=high else None


def minimum_capacity(steps,g,limited=False):
    """Smallest charge-storage bound consistent with g, starting anywhere."""
    below=above=need=0.
    for x in steps:
        below=max(0.,below-x.high+g*x.vmin)
        if limited:
            above=max(0.,above+x.low-g*x.vmax-x.sink)
        need=max(need,above,below)
    return need


def first_exclusion(steps,threshold,capacity):
    """First checkpoint rejecting this and all larger loads, no sink cap."""
    state=(0.,capacity)
    elapsed=0.
    for endpoint,x in enumerate(steps,1):
        elapsed+=x.hours
        state=update(state,x,threshold,capacity)
        if state is None:
            return endpoint,elapsed
    return None,None


@dataclass(frozen=True)
class Certificate:
    low:float
    high:float
    lower_witness:tuple
    upper_witness:tuple

    def feasible(self):
        return isfinite(self.low) and self.low<=self.high

    def contains(self,g):
        return self.low<=g<=self.high


def solve(steps,capacity):
    """Simultaneous lower/upper witnesses. Unlimited sink uses [0, high].

    Each witness (i,j) denotes the constraints accumulated over steps[i:j].
    A zero-exposure violation is recorded as infinite conflict.
    """
    if not steps or not isfinite(capacity) or capacity<=0:
        raise ValueError('missing history or invalid capacity')
    lower,upper=0.,inf
    a,b=(),()
    for i in range(len(steps)):
        p,q=-capacity,capacity
        v,w=0.,0.
        for j in range(i,len(steps)):
            x=steps[j]
            p+=x.low-x.sink
            q+=x.high
            v+=x.vmax
            w+=x.vmin
            if v:
                if p>lower*v:
                    lower=p/v
                    a=(i,j+1)
            elif p>0:
                lower,a=inf,(i,j+1)
            if w:
                if q<upper*w:
                    upper=q/w
                    b=(i,j+1)
            elif q<0:
                upper,b=-inf,(i,j+1)
    return Certificate(lower,upper,a,b)


def witness(pair):
    return '-'.join(str(x) for x in pair)
