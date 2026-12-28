"""Posterior-dependent deadlines. Units are Ah, with scaled clocks L × hours."""
from dataclasses import dataclass
from fractions import Fraction as F
from span_lower import a,b,d,A,B,D,Line,rho,K,check

j = F(121,14400)               # ±60.5 s about unrounded command
eta = F(30,7200)
u = F(".032")
Q = F("3.4")
GAPS = (5313,5371,5296)         # seconds, beginning at the first origin
END = Line(1,-d)


def X(L):
    return Line(1-(1-B)*L.m,-(1-B)*(L.h+D)-j)


def Y(L):
    return Line(L.m-(1-A),L.h+j+(1-A)*D)


def report_step(L):
    """One more trial, assuming every silence test is redundant."""
    U,V = X(L),Y(L)
    m = L.m*V.m/U.m
    return Line(m,L(U.inverse(V.h)))


def continuation():
    lines = [END]
    for _ in range(3):
        lines.insert(0,report_step(lines[0]))
    return tuple(lines)


AFTER = continuation()          # AFTER[i] is required trimmed lower after group i


def lead(i,y):
    """Smallest report-protecting lead for the single-trial groups."""
    check(1<=i<=3)
    return Y(AFTER[i])(y)


def cutoff(i,y,gaps=GAPS):
    """True stop horizon guaranteed visible by the current decision time."""
    return F(gaps[i],7200)-lead(i+1,y)-j-rho


def initial(y,gaps=GAPS):
    L = AFTER[0]
    s = cutoff(0,y,gaps)
    return max(Y(L)(y),A*L(y)+j-(1-A)*s)


def first(gaps=GAPS):
    L = AFTER[0]
    x = initial(b,gaps)
    mid = X(L).inverse(x)
    z = initial(mid,gaps)
    return (x,z),mid,L(X(L).inverse(z))


def minima():
    """Coordinate minima within the stated affine certificate family."""
    L = AFTER[0]
    last = L.inverse(a)
    bound = Y(L).inverse(X(L)(last))
    needed_s = (A*L(b)+j-X(L)(bound))/(1-A)
    p = [needed_s+lead(1,b)+j+rho]
    for i in (1,2):
        L = AFTER[i]
        p.append(lead(i+1,b)+j+rho+b-L(b)-D)
    return tuple(v*7200 for v in p)


def certificate(gaps=GAPS):
    """Affine comparisons over the entire possible upper-endpoint range."""
    check(d>D+2*eta and len(gaps)==3 and min(gaps)>0)
    for i,L in enumerate(AFTER):
        U,V = X(L),Y(L)
        check(L.m>0 and U.m>0 and V.m>0)
        for y in (a+d,b):
            check(L(y)<=y-d and 0<V(y)<=U(y)<K-j)
            if i<3:
                check(cutoff(i,y,gaps)>0)
                if i:
                    check(cutoff(i,y,gaps)>=y-L(y)-D)
                    check(1-L.m+Y(AFTER[i+1]).m>0)
                else:
                    check(initial(y,gaps)<=U(y))
    (x,z),mid,wanted = first(gaps)
    check(x>z>0 and a+d<mid<b and wanted<=a)
    check(initial(mid,gaps)==Y(AFTER[0])(mid))
    return a-wanted


def command(x):
    """Issued command age, seconds since that specimen's origin."""
    return round(7200*(K-x))


@dataclass(frozen=True)
class Packet:
    reading: F       # Ah
    stamp: F         # L times reported stop age minus L*T
    arrival: F       # L times actual receipt age minus L*T


def constrain(x,packet):
    """Necessary constraints on the trim using one charge and end report."""
    q,s = packet.reading,packet.stamp
    lo = max(0,q-D/2,(s-eta+x-j)/A)
    hi = min(Q,q+D/2,(s+eta+x+j)/B)
    if lo>hi:
        raise ValueError("Incompatible reading")
    late = min(s+eta,-x+j+A*lo)
    early = max(s-eta,-x-j+B*hi)
    return lo-max(0,late),hi+max(0,-early)


def update(i,band,leads,packets,gaps=GAPS):
    """Offline replay. Only inspect readings visible at each deadline.

    A missing result updates the lower endpoint and can later be replaced
    at a postponed deadline. Forget all outstanding results once committed.
    """
    check(0<=i<=3 and len(leads)==len(packets)==(2 if i==0 else 1))
    lo,hi = band
    log = []
    while True:
        old = hi
        s = None if i==3 else cutoff(i,old,gaps)
        returned = 0
        for x,p in zip(leads,packets):
            if s is None or p.arrival <= s+rho:
                l,h = constrain(x,p)
                lo,hi = max(lo,l),min(hi,h)
                returned += 1
            else:
                lo = max(lo,(x+s-j)/A-s)
        log.append((s,returned))
        if hi==old or hi-lo<=d or s is None:
            break
        check(len(log)<=len(packets))
    if hi-lo>d:
        check(i<3 and lo>=AFTER[i](hi))
    return (lo,hi),log
