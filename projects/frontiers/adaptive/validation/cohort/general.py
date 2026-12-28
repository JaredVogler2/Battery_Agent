"""Worst-diameter bounds when all specimens recover from one origin.

No instrument control. Trial times, tolerances and widths are rational.
"""
from dataclasses import dataclass
from fractions import Fraction as R

from elapsed import Pair, num


@dataclass(frozen=True)
class Prices:
    lower: R
    fixed: R
    lock_lag: R
    floor: R


def simultaneous(g,n,drift=0,error=0):
    """Bound any policy, including those that use nonarrival as a signal.

    The actual start lies in h +/- drift. The commitment deadline is h-drift.
    A charge estimate +/- error is returned at the exact end plus a known lag.
    More informative meters (e.g. a live current channel) are outside this game.
    """
    drift,error=num(drift),num(error)
    if type(n) is not int or n<1:
        raise ValueError("Need a positive specimen budget")
    if not (0<=error<=g.fast*drift and g.L*(g.T-2*drift)>=g.A*g.b):
        raise ValueError("Check meter and accessible starts")
    u,w=g.pad,g.b-g.a
    A,B=g.A,g.B
    j,D=g.L*drift,2*error
    C=2*j+(2-A-B)*D
    floor=max(D,((A-B)*g.b+C)/(2-B))
    if floor>=w:
        return Prices(w+u,w+u,R(0),w+u)
    k=(B/A)**n
    t=(1-k)/(A-B) if A>B else n/A
    den=1+(2-A)*t
    F=(g.b-k*g.a+t*C)/den
    base=(1-A)*g.b-2*j-(2-A)*D
    path=(g.b-k*(base-g.rho)+t*C)/(den+k)
    lower=F if n==1 else max(floor,min(F,path))
    if A==B and not j and n>1:
        limited=(A*(2-A)*g.b-(1-A)*g.L*g.T+g.rho)/(A*(2-A)*den+1)
        lower=max(lower,min(F,limited))
    sufficient=R(0) if n==1 else max(R(0),(base+F-g.a)/g.L)
    return Prices(u+lower,u+F,sufficient,u+floor)


def probes(g,n,m):
    """Split into m outcome intervals with m-1 pilots and n-m+1 final trials."""
    if type(n) is not int or type(m) is not int or not 1<=m<=n:
        raise ValueError("Need 1 <= intervals <= budget")
    a,b,A,B=g.a,g.b,g.A,g.B
    edge=B*((1-A)*b-g.rho)/A
    if m==1 or a>=edge:
        return ()
    pivot=A*b+g.rho
    ratio=(B/A)**(n-m+2)
    offset=((edge-a)/m if ratio==1 else
            (edge-ratio**m*a)*(1-ratio)/(1-ratio**m))
    z,xs=a,[]
    for _ in range(m-1):
        z=ratio*z+offset
        xs.append(pivot+A*z)
    if xs[-1]>g.L*g.T:
        raise ValueError("Need earlier access for these exploratory trials")
    return tuple(xs)


def probe_bound(g,n,m):
    """Fixed reserve for the worst possible bracket after m-1 pilots."""
    xs=probes(g,n,m)
    if not xs:
        return simultaneous(g,n).fixed
    # The adjacent brackets have equal fixed price. Each is wider than
    # its irreducible floor even when the hidden rate can vary.
    last=(xs[-1]-g.A*g.b-g.rho)/g.A
    high=Pair(g.L,g.T,g.cap,last-g.mismatch,g.high,g.slow,g.fast,
              g.mismatch,g.delay)
    return simultaneous(high,n-len(xs)).fixed


def reserve(g,n,m,returned):
    """Return a trimmed bracket and late test leads using availability alone.

    returned[i] is True iff report i has arrived by age T - b/slow.
    Nominal leads are in ascending order for pilots and descending for the
    final batch. Send the largest lead first.
    """
    xs=probes(g,n,m)
    if len(returned)!=len(xs) or any(type(v) is not bool for v in returned):
        raise ValueError("Need a Boolean for each probe")
    low,high=g.a,g.b
    pivot=g.A*g.b+g.rho
    for x,early in zip(xs,returned):
        if early:
            high=min(high,pivot+(x-pivot)/g.B)
        else:
            low=max(low,(x-pivot)/g.A)
    # If empty the underlying reference interval measures at most 2u.
    d=probe_bound(g,n,m)-g.pad
    trials=[]
    v=low
    for _ in range(n-len(xs)):
        if v+d>=high:
            break
        x=min(g.A*high-d,g.B*v+d)
        trials.append(x)
        v=(x+(1-g.A)*d)/g.A
    if v+d<high:
        raise ArithmeticError("Insufficient reserve")
    return low,high,tuple(reversed(trials))

def short_edge(g):
    """Best cut b* under the available lead, for a known exact rate."""
    if g.A!=g.B:
        raise ValueError("Need a known rate")
    A=g.A
    return min(g.b,(g.L*g.T-(1-A)*g.rho)/(A*(2-A)))


def limited(g,n,k,m):
    """Two sets of trials when access starts late.

    k fixed upper-range starts. Reserve n-k for a censored pilot design.
    Returns the overall diameter bound, the k leads, and the lower-range
    problem to submit to probes/reserve. Compare with simultaneous(...).fixed.
    """
    if type(n) is not int or type(k) is not int or not 1<=k<n:
        raise ValueError("Need at least one trial in each range")
    mid=short_edge(g)
    if not g.a<mid<g.b or (1-g.A)*mid<=g.rho+g.a:
        raise ValueError("Split has no advantage")
    lo=Pair(g.L,g.T,g.cap,g.low,mid+g.mismatch,g.slow,g.fast,g.mismatch,g.delay)
    left=probe_bound(lo,n-k,m)-g.pad
    # Cover v >= mid-d, including pairs crossing the dividing point.
    # Charge one additional gap to the high range to ensure overlap.
    right=(g.b-mid)*g.A/(k*(2-g.A))
    leads=[]
    for i in range(k):
        leads.append(g.A*g.b-right-i*(2-g.A)*right)
    return g.pad+max(left,right),tuple(leads),lo
