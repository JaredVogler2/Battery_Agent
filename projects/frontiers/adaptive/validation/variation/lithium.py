"""Reassess the six measured post-rest capacities of Zhang et al. (2016)."""
from dataclasses import dataclass
import csv
from fractions import Fraction as R
from planner import HERE, Band, Trial, Meter, observe, tolerance

L = R("0.5")  # A. Scenario, not an observed bound
Q = R("3.4")  # Ah


@dataclass(frozen=True)
class Reading:
    hours: R
    rate: R
    observed: R
    error: R

    @property
    def low(self):
        return max(R(0),self.observed-self.error)

    @property
    def high(self):
        return min(Q,self.observed+self.error)

    def age(self,q):
        return self.hours+q/self.rate


def data(fast_error=0,slow_error=None):
    fast_error=tolerance(fast_error)
    slow_error=fast_error if slow_error is None else tolerance(slow_error)
    samples=[]
    with (HERE.parent/'physical'/'zhang.csv').open() as f:
        for row in csv.DictReader(f):
            if row['arm']=='experiment' and row['first_C']=='1':
                r=Q*R(row['second_C'])
                q=R(row['second_by_difference_Ah'] or row['second_marker_Ah'])
                samples.append(Reading(R(row['rest_min'])/60,r,q,
                                       fast_error if r==Q else slow_error))
    return sorted(samples,key=lambda x:x.hours)


def prior(samples,u):
    """Monotone parent only. No concavity in this forecasting exercise."""
    b=Band(L,Q)
    for s in samples:
        b=observe(b,Trial(s.hours,Meter.fixed(s.rate,error=s.error)),s.observed,u)
    return b


def conditions(samples,speed=L):
    """All nonnegative slope and mismatch inequalities for a concave parent.

    Each slope candidate is (constant, coefficient of u, name).
    """
    for j,y in enumerate(samples):
        if speed<=0 or y.rate<=speed:
            raise ValueError("Need first-stop regime")
        t=y.age(y.high)
        lower=[(R(0),R(0),"zero")]
        upper=[(speed,R(0),"speed"),(y.high/t,1/t,"origin")]
        ties=[]
        for i,x in enumerate(samples):
            dt=x.age(x.low)-t
            if dt==0:
                ties.append(((x.low-y.high)/2,i))
            else:
                (lower if dt>0 else upper).append(((x.low-y.high)/dt,-2/dt,str(i)))
        yield j,t,y.high,lower,upper,ties


def needed(samples,speed=L):
    """Smallest possible u in Ah. Return the controlling support constraint."""
    cuts=[(R(0),"nonnegative")]
    for j,_,_,lower,upper,ties in conditions(samples,speed):
        cuts.extend((z,f"tie-{j}-{i}") for z,i in ties)
        for a,b,i in lower:
            for c,d,k in upper:
                if d>b:
                    cuts.append(((a-c)/(d-b),f"{k}-{j}-{i}"))
                elif c<a:
                    raise ValueError("Impossible fixed slopes")
    return max(cuts)


def witness(samples,u,speed=L):
    """Give common concave parent as min intercept+slope*t, and fresh shifts."""
    u=tolerance(u)
    lines=[(Q,R(0))]
    for j,t,h,lower,upper,ties in conditions(samples,speed):
        slope=max(a+b*u for a,b,_ in lower)
        if slope>min(c+d*u for c,d,_ in upper) or any(z>u for z,_ in ties):
            raise ValueError("Insufficient mismatch")
        lines.append((h+u-slope*t,slope))

    def parent(t):
        return min(a+b*t for a,b in lines)
    records=[]
    for x in samples:
        q=min((a+b*x.hours)/(1-b/x.rate) for a,b in lines)
        stop=min(x.high,max(x.low,q))
        shift=stop-parent(x.age(stop))
        if abs(shift)>u:
            raise ArithmeticError("Bad witness")
        records.append((stop,shift))
    return lines, records
