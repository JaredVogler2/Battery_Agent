"""Common-origin groups with a deadline for using each group's reports.

Each group has its own recovery origin. Durations in hours. Instrument data
are silent until the end and an optional fixed lag have both elapsed.
"""
from dataclasses import dataclass
from fractions import Fraction as R
import sys

from elapsed import Pair,HERE,num,Game,Band,Meter,Trial,observe
from planner import compact,ev
sys.path.insert(0,str(HERE.parent/"review"))
from batches import maps,prepend,validate


@dataclass(frozen=True)
class Setting:
    pair: Pair
    drift: R
    error: R
    goal: R
    stamp: R = R(0)

    def __post_init__(self):
        for k in ("drift","error","goal","stamp"):
            object.__setattr__(self,k,num(getattr(self,k)))
        g=self.pair
        if not 0<=self.error<=g.fast*self.drift:
            raise ValueError("Need nonnegative tolerances with e <= fast * drift")
        if g.L*(g.T-2*self.drift)<g.A*g.b:
            raise ValueError("Insufficient lead time")
        if self.stamp<0 or self.D+2*g.L*self.stamp>self.d:
            raise ValueError("End timestamp not precise enough for this certificate")
        if not self.floor<=self.d<g.b-g.a:
            raise ValueError("Need a nontrivial attainable width")

    @property
    def d(self):
        return self.goal-self.pair.pad

    @property
    def j(self):
        return self.pair.L*self.drift

    @property
    def D(self):
        return 2*self.error

    @property
    def floor(self):
        g=self.pair
        return max(self.D,((g.A-g.B)*g.b+2*self.j+(2-g.A-g.B)*self.D)/(2-g.B))

    @property
    def meter(self):
        g=self.pair
        return Meter(g.slow,g.fast,self.drift,self.error)

    @property
    def maxlead(self):
        """Maximum needed commitment lead for this family, including jitter."""
        g=self.pair
        return g.A*g.b-self.d+2*self.j+(1-g.A)*self.D

    def origin_gap(self,s):
        """Sufficient delay between successive recovery origins."""
        g=self.pair
        return (self.maxlead+num(s))/g.L+g.delay

    def necessary_span(self,n):
        """Path lower bound on time between first and final origin."""
        if type(n) is not int or n<=0:
            raise ValueError("Need a positive budget")
        g=self.pair
        A,B=g.A,g.B
        k=(B/A)**n
        t=(1-k)/(A-B) if A>B else n/A
        C=2*self.j+(2-A-B)*self.D
        edge=(g.b+t*C-(1+(2-A)*t)*self.d)/k
        if edge<=g.a:
            return R(0)
        base=(1-A)*g.b+self.d-2*self.j-(2-A)*self.D
        return max(R(0),g.delay+(edge-base)/g.L)

    def update(self,band,starts,reports,s=None):
        """Update using (charge, reported end age) or None for silence.

        s=L*(observation age - T), with observation age before report lag.
        In the final batch use s=None and collect all reports.
        """
        g=self.pair
        if len(starts)!=len(reports) or (band.speed,band.cap)!=(g.L,g.cap):
            raise ValueError("Check report count and history")
        t=g.T+num(s)/g.L if s is not None else None
        for h,r in zip(starts,reports):
            trial=Trial(h,self.meter)
            if r is None:
                if t is None:
                    raise ValueError("Missing final report")
                q=max(R(0),g.slow*(t-h-self.drift))
                if q>=g.cap:
                    raise ValueError("Silence after the last possible stop")
                floor=(t,max(R(0),q-g.mismatch))
                band=Band(band.speed,band.cap,band.floors+(floor,),band.roofs)
            else:
                q,end=r
                if t is not None and num(end)-self.stamp>t+g.delay:
                    raise ValueError("Report unavailable at deadline")
                band=observe(band,trial,q,g.mismatch,end,self.stamp)
        return band


@dataclass(frozen=True)
class Stage:
    setup: Setting
    slack: R | None

    def boundaries(self,knots):
        """Continuous feasible lead intervals, including the missing data case."""
        q,s=self.setup,self.slack
        A,B=q.pair.A,q.pair.B
        if s is not None and s<q.d-q.D:
            raise ValueError("Use a reveal horizon covering the prescribed gap")
        def plus(v,y):
            return y-(1-B)*v-q.j-(1-B)*q.D

        def minus(v,y):
            full=v-(1-A)*y+q.j+(1-A)*q.D
            return full if s is None else max(full,A*v+q.j-(1-A)*s)

        points=[]
        for (a,b),(c,d) in zip(knots,knots[1:]):
            points.append((a,b))
            if s is not None and b-a>q.D+s>d-c:
                v=a+(c-a)*(b-a-q.D-s)/(b-a-d+c)
                points.append((v,v+q.D+s))
        points.append(knots[-1])
        if any(minus(v,y)>plus(v,y) for v,y in points):
            raise ArithmeticError("Inconsistent lead interval")
        high=compact((v,plus(v,y)) for v,y in points)
        inv=compact((minus(v,y),v) for v,y in points)
        if high[-1][1]>inv[-1][0]:
            inv=compact((*inv,(high[-1][1],knots[-1][0])))
        return high,inv


def choose(setup,order,slacks,band=None):
    """First batch of a sufficient fixed-spacing plan.

    Call again on remaining batches with the updated band. A None return
    means the family cannot certify the goal. () means the goal is met.
    """
    validate(order)
    g=setup.pair
    if not order or len(order)!=len(slacks)+1:
        raise ValueError("Need one fewer time interval than groups")
    if band is None:
        band=g.prior
    old=band.limits(g.T)
    if not g.low<=old.low<=old.high<=g.high:
        raise ValueError("The band exceeds the original limits")
    if old.high-old.low<=setup.goal:
        return ()
    low,high=old.low+g.mismatch,old.high-g.mismatch
    reach=((R(0),setup.d),(high-setup.d,high))
    stages=[Stage(setup,num(s)) for s in slacks]+[Stage(setup,None)]
    for stage,k in reversed(list(zip(stages,order))[1:]):
        reach=prepend(stage,reach,k)
    if low>=reach[-1][0]:
        # Optional early groups can be skipped. Use a redundant resolving
        # measurement to keep the empty tuple exclusive to completed cases.
        return (g.T-(setup.maxlead-setup.j)/g.L,)
    advance,select=maps(stages[0],reach)
    starts=[]
    for _ in range(order[0]):
        x=min(ev(select,low),setup.maxlead-setup.j)
        starts.append(g.T-x/g.L)
        low=ev(advance,low)
        if low>=reach[-1][0]:
            return tuple(sorted(starts))
    return None


def span(setup,slacks):
    return sum((setup.origin_gap(s) for s in slacks),R(0))


def bracket(setup,order,steps=22):
    """Smallest sufficient *uniform* slack for this fixed order, by bisection."""
    if len(order)==1:
        ok=choose(setup,order,()) is not None
        return (R(0),R(0)) if ok else (None,None)
    g=setup.pair
    def works(s):
        return choose(setup,order,(s,)*(len(order)-1)) is not None
    lo,hi=setup.d-setup.D,g.b-g.a-setup.D
    if works(lo):
        return lo,lo
    if not works(hi):
        return None,None
    for _ in range(steps):
        mid=(lo+hi)/2
        if works(mid):
            hi=mid
        else:
            lo=mid
    return lo,hi
