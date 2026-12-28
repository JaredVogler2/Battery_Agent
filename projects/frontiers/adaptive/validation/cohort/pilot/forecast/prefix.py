"""Exact feasible-prefix tests, shortest separation and a causal discrete decoder.

Ticks are 100 microseconds. Voltage units are 100 microvolts.
The continuous interpretation takes the polygonal lines as given functions.
"""
from bisect import bisect_right
from fractions import Fraction as F
from itertools import combinations
from typing import NamedTuple

from archive import GRID

MODES = ('continuous','grid','index')


def at(series, t):
    """Value of a piecewise linear interpolant in its closed time range."""
    if not series[0][0] <= t <= series[-1][0]:
        raise ValueError('time outside series')
    k = bisect_right(series,t,key=lambda x:x[0])-1
    a,x = series[k]
    if a==t:
        return x
    b,y = series[k+1]
    return x + F((y-x)*(t-a),b-a)


def grid(series, mode, tick=GRID):
    """Regular sample clock. The final fractional row has no observation slot."""
    if tick<=0:
        raise ValueError('period')
    if mode=='index':
        if tick!=GRID or not (len(series)-2)*tick<series[-1][0]<(len(series)-1)*tick:
            raise ValueError('check sampling jitter')
        return [v for t,v in series[:-1]]
    if mode!='grid':
        raise ValueError('not a discrete clock')
    return [at(series,t) for t in range(0,series[-1][0]+1,tick)]


def points(curves, mode, i, j, sampled=None, tick=GRID):
    """Exact differences i-j. Extrema occur at endpoints including the deadline."""
    x,y = curves[i],curves[j]
    end = min(x[-1][0],y[-1][0])
    if mode=='continuous':
        knots = {s for z in (x,y) for s,v in z if s<=end}
        return [(s,at(x,s)-at(y,s)) for s in sorted(knots)]
    if sampled is None:
        sampled = {k:grid(curves[k],mode,tick) for k in (i,j)}
    return [(k*tick,a-b) for k,(a,b) in enumerate(zip(sampled[i],sampled[j]))]


def compatible(lo, hi, e, b):
    """Exact overlap for pointwise radius e and per-trace offset radius b."""
    if e<0 or b<0 or lo>hi:
        raise ValueError('invalid range')
    return max(hi-2*e,-2*b) <= min(lo+2*e,2*b)


def noise_required(lo, hi, b):
    """Smallest pointwise radius allowing a common record at fixed bias bound."""
    if b<0 or lo>hi:
        raise ValueError('invalid range')
    return max(F(hi-lo,4),F(max(hi,-lo),2)-b)


class Edge(NamedTuple):
    time: F
    separates_at_equality: bool


class Pair:
    def __init__(self, i, j, duration_i, duration_j, values, continuous):
        self.ids = (i,j)
        self.early = min(duration_i,duration_j)
        self.error = F(abs(duration_i-duration_j),2)
        if not values or values[0][0]!=0 or values[-1][0]>self.early:
            raise ValueError('pair support')
        if continuous and values[-1][0]!=self.early:
            raise ValueError('no terminal segment')
        self.values = values
        self.continuous = continuous
        low = high = values[0][1]
        self.records = [(0,low,high)]
        for n,(s,d) in enumerate(values[1:],1):
            if d<low or d>high:
                low,high = min(low,d),max(high,d)
                self.records.append((n,low,high))

    def extrema(self, warning):
        end = self.early-warning
        if warning<0 or end<0:
            raise ValueError('unattainable warning')
        k = bisect_right(self.records, end, key=lambda r:self.values[r[0]][0])-1
        _,lo,hi = self.records[k]
        if self.continuous:
            last = at(self.values,end)
            lo,hi = min(lo,last),max(hi,last)
        return lo,hi

    def split(self, e, b):
        """First distinguishing slot or infimum time, with exact closure flag."""
        # Feasibility is monotone in the record index.
        k = bisect_right(self.records, False,
                         key=lambda r:not compatible(r[1],r[2],e,b))
        if k==len(self.records):
            return None
        n,lo,hi = self.records[k]
        t,d = self.values[n]
        if n==0 or not self.continuous:
            return Edge(F(t),True)
        prev,x = self.values[n-1]
        # All deltas up to prev are compatible. Adding one new delta
        # keeps compatibility precisely within the following closed interval.
        _,l,h = self.records[k-1]
        left = max(h-4*e,-2*(e+b))
        right = min(l+4*e,2*(e+b))
        if not left<=x<=right or left<=d<=right:
            raise ArithmeticError('crossing')
        boundary = left if d<left else right
        return Edge(prev + F((t-prev)*(boundary-x),d-x),False)


def pairs(curves, mode, tick=GRID):
    sampled = None
    if mode!='continuous':
        sampled = {i:grid(s,mode,tick) for i,s in curves.items()}
    for i,j in combinations(curves,2):
        yield Pair(i,j,curves[i][-1][0],curves[j][-1][0],
                   points(curves,mode,i,j,sampled,tick),mode=='continuous')


def worst(pairs_, warning, e, b):
    """Return optimal radius and a maximizing pair, or zero and no pair."""
    hit = max((p for p in pairs_ if compatible(*p.extrema(warning),e,b)),
              key=lambda p:p.error,default=None)
    return (hit.error, hit) if hit else (F(0),None)


def horizon(pairs_, e, b, goal):
    """Supremum warning for a fixed allowed error, attained flag and bottleneck.

    Requires the list of all unordered pairs, at least two trajectories.
    """
    if not pairs_ or min(e,b,goal)<0:
        raise ValueError('need at least one pair and nonnegative radii')
    cap = min(p.early for p in pairs_)
    closed = True
    bottleneck = None
    for p in pairs_:
        if p.error<=goal:
            continue
        split = p.split(e,b)
        if split is None:
            return None,False,p
        h = p.early-split.time
        if h<cap or (h==cap and (not split.separates_at_equality or bottleneck is None)):
            cap,closed,bottleneck = h,split.separates_at_equality,p
    if cap==0 and not closed:
        return None,False,bottleneck
    return F(cap),closed,bottleneck


def forecast(durations, sampled, measurements, warning, e, b, tick=GRID):
    """Consume only available observations before the first plausible deadline.

    Returns (issuance tick, point estimate, minimum duration, maximum duration,
    candidate keys). Raises on missing data or model rejection. The observer
    must provide a complete common-clock stream through the decision.
    """
    if not durations or min(warning,e,b)<0 or warning>min(durations.values()) or tick<=0:
        raise ValueError('configuration')
    viable = {i:(-b,b) for i in durations}
    k = 0
    stream = iter(measurements)
    while True:
        end = min(durations[i] for i in viable)-warning
        if k*tick>end:
            stop = max(durations[i] for i in viable)
            start = end+warning
            return end,F(start+stop,2),start,stop,tuple(viable)
        try:
            reading = next(stream)
        except StopIteration as exc:
            raise ValueError('missing measurement') from exc
        if not isinstance(reading,(int,F)):
            raise ValueError('use exact finite readings')
        for i,(low,high) in list(viable.items()):
            residual = reading-sampled[i][k]
            low,high = max(low,residual-e),min(high,residual+e)
            if low>high:
                del viable[i]
            else:
                viable[i]=(low,high)
        if not viable:
            raise ValueError('out of dictionary')
        k+=1
