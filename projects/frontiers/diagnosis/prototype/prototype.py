"""F11 paired-rest prototype. No third-party runtime dependencies.

Input arm times in seconds from last active sample, voltage in mV. Arm labels
refer to the preceding pulse. Output drift is mV per 550 s, positive for loss.
"""
from dataclasses import dataclass
from itertools import combinations
from math import exp, log, isfinite

WINDOW = 550.
START = .1
EPS = 1e-8  # numerical slack per inequality in mV


def envelope(t, u):
    """Maximum change of a unit exponential over t to u after the launch."""
    if not 0 < t < u:
        raise ValueError('clock outside positive range')
    x = t/u
    return (1-x)*exp(log(x)*x/(1-x))


@dataclass(frozen=True)
class Interval:
    low: float
    high: float

    def shift(self, drift):
        return Interval(self.low+drift,self.high+drift)

    def contains(self, d):
        return self.low<=d<=self.high

    def state(self, cut=.5):
        if self.low>self.high:
            return 'conflict'
        if self.high<0:
            return 'rise'
        if self.low>cut:
            return 'above'
        if self.high<cut:
            return 'below'
        return 'abstain'


def intersect(intervals):
    rows = list(intervals)
    return Interval(max(r.low for r in rows),min(r.high for r in rows))


def estimate(discharge,charge,error=.1,mismatch=.5,cap=200.,align=True):
    """Necessary interval only. Input tuples contain matched elapsed times and voltages.

    Positive and negative relaxation each have total mass <= cap at START.
    Mismatch limits the total variation of the difference of their spectra.
    The check permits unknown, different voltage offsets on the two arms.
    """
    td,vd = discharge
    tc,vc = charge
    if len({len(x) for x in (td,vd,tc,vc)})!=1 or len(td)<2:
        raise ValueError('need at least two paired times')
    if (min(error,mismatch,cap)<0 or not all(map(isfinite,[*td,*vd,*tc,*vc,error,mismatch,cap]))
            or any(min(t)<=START or any(a>=b for a,b in zip(t,t[1:])) for t in (td,tc))):
        raise ValueError('invalid inputs')
    t = [(a+b)/2 for a,b in zip(td,tc)]
    v = [(a+b)/2 for a,b in zip(vd,vc)]
    # Derivative bound at and between either timestamp and its matched mean.
    shifts = [.37*cap*abs(a-b)/(2*(min(a,b)-START)) if align else 0.
              for a,b in zip(td,tc)]
    intervals = []
    for i,j in combinations(range(len(t)),2):
        coeff = (t[j]-t[i])/WINDOW
        difference = v[i]-v[j]
        radius = 2*error+shifts[i]+shifts[j]+EPS
        radius += mismatch*envelope(t[i]-START,t[j]-START)/2
        # The discharge recovery can only subtract from the apparent drop,
        # the charge recovery can only add to it.
        per_arm = 2*error+EPS
        low = (vd[i]-vd[j]-per_arm)*WINDOW/(td[j]-td[i])
        high = (vc[i]-vc[j]+per_arm)*WINDOW/(tc[j]-tc[i])
        intervals.append(Interval(max(low,(difference-radius)/coeff),
                                  min(high,(difference+radius)/coeff)))
    return intersect(intervals)


def slope(arm, i, j):
    t,v=arm
    return (v[i]-v[j])*WINDOW/(t[j]-t[i])


def paired_slope(discharge,charge,i,j):
    td,vd=discharge
    tc,vc=charge
    return ((vd[i]-vd[j]+vc[i]-vc[j])*WINDOW/
            (td[j]-td[i]+tc[j]-tc[i]))


def inject(arm,drift):
    t,v=arm
    return t,[y-drift*s/WINDOW for s,y in zip(t,v)]


def bend(arm, polarity, first=False):
    """Sharp least uniform error allowing convexity (+) or concavity (-).

    Expects integer microsecond timestamps and drops in 100 nV units.
    Returns numerator and denominator in mV, plus the zero-based witness.
    """
    t,z=arm
    if polarity not in (-1,1) or len(t)!=len(z) or len(t)<3:
        raise ValueError('need three samples')
    best,unit,at=0,1,None
    for i,j,k in combinations(range(3 if first else len(t)),3):
        left,right=t[j]-t[i],t[k]-t[j]
        if min(left,right)<=0:
            raise ValueError('unordered timestamps')
        num=polarity*(right*(z[i]-z[j])+left*(z[k]-z[j]))
        den=2*10000*(left+right)
        if num*unit>best*den:
            best,unit,at=num,den,(i,j,k)
    return best,unit,at
