"""Finite-budget independent specimen and clock tolerances. Rational offline math."""
from dataclasses import dataclass
from fractions import Fraction as R
from pathlib import Path
import sys
from bisect import bisect_right

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from inverse import Incompatible, num
from retime import Band, Meter, Trial
from endpoint import observe as stamp_observe


def tolerance(x):
    x = num(x)
    if x < 0:
        raise ValueError("Negative tolerance")
    return x


def observe(band, trial, report, mismatch, stamp=None, eta=0):
    """One fresh curve per trial. Soften the inventory anchors only."""
    u = tolerance(mismatch)
    raw = Band(band.speed,band.cap)
    if stamp is None:
        if num(eta):
            raise ValueError("Need an end report")
        new = raw.observe(trial,report)
    else:
        new = stamp_observe(raw,trial,report,stamp,eta)
    floor = tuple((s,max(R(0),q-u)) for s,q in new.floors)
    roof = tuple((s,min(band.cap,q+u)) for s,q in new.roofs)
    return Band(band.speed,band.cap,band.floors+floor,band.roofs+roof)


def compact(points):
    """Increasing abscissas. Remove duplicate and collinear knots."""
    out = []
    for x,y in points:
        if out and out[-1]==(x,y):
            continue
        if out and x <= out[-1][0]:
            raise ValueError("Nonincreasing knot abscissa")
        if len(out)>1:
            (a,b),(c,d) = out[-2:]
            if (x-c)*(d-b)==(c-a)*(y-d):
                out.pop()
        out.append((x,y))
    return tuple(out)


def ev(knots,x):
    if not knots[0][0] <= x <= knots[-1][0]:
        raise ValueError(f"{x} outside knot domain")
    i = bisect_right(knots,x,key=lambda p:p[0])-1
    a,b=knots[i]
    if x==a:
        return b
    c,d=knots[i+1]
    return b+(x-a)*(d-b)/(c-a)


def suffix_min(knots):
    """Exact right-to-left running minimum of a continuous polygonal line."""
    rev=[knots[-1]]
    for (x,y),(z,w) in reversed(list(zip(knots,knots[1:]))):
        low=rev[-1][1]
        if y<low<w:
            rev.append((x+(low-y)*(z-x)/(w-y),low))
        rev.append((x,min(y,low)))
    return compact(reversed(rev))


def compose(outer,inner):
    """outer(inner(z)), inner nondecreasing. Include crossings of outer knots."""
    out=[(inner[0][0],ev(outer,inner[0][1]))]
    for (a,b),(c,d) in zip(inner,inner[1:]):
        if b > d:
            raise ValueError("Inner function must be nondecreasing")
        if b < d:
            for y,v in outer:
                if b < y < d:
                    out.append((a+(y-b)*(c-a)/(d-b),v))
        out.append((c,ev(outer,d)))
    return compact(out)


@dataclass(frozen=True)
class Schedule:
    width: R
    passes: bool
    start: R | None = None


@dataclass(frozen=True)
class Game:
    """Same instrument for each fresh trial. eta=None means no end report."""
    L: R
    cap: R
    target: R
    meter: Meter
    eta: R | None = None
    mismatch: R = R(0)

    def __post_init__(self):
        for k in ('L','cap','target','mismatch'):
            object.__setattr__(self,k,tolerance(getattr(self,k)))
        if self.eta is not None:
            object.__setattr__(self,'eta',tolerance(self.eta))
        m=self.meter
        if not 0 < self.L < m.slow:
            raise ValueError("Need 0 < L < slowest rate")
        if self.eta is not None and m.error > m.fast*m.drift:
            raise ValueError("End clock may resolve charge, outside common-report theorem")
        if self.target < 2*m.drift+self.cap/m.slow:
            raise ValueError("Insufficient access to all prior intervals")

    @property
    def scales(self):
        m=self.meter
        a,b=self.L/m.slow,self.L/m.fast
        return a,b,a-b,2*m.error,self.L*m.drift

    @property
    def gate(self):
        return None if self.eta is None else 2*(self.meter.error+self.L*self.eta)

    def floor(self,b):
        A,B,H,D,j=self.scales
        blind=max(D,(H*b+2*j+(1-B)*D)/(1+H))
        exact=max(D,(H*b+2*j+(2-A-B)*D)/(2-B))
        return blind if self.gate is None else min(blind,max(exact,self.gate))

    def limit(self,a,b):
        a,b = self.validate(a,b)
        pad=2*self.mismatch
        if b-a <= pad:
            return b-a
        return min(b-a,pad+self.floor(b-self.mismatch))

    def validate(self,a,b):
        a,b = num(a),num(b)
        if not 0<=a<=b<=self.cap:
            raise ValueError("Bad prior interval")
        return a,b

    def boundaries(self,knots):
        """Upper start parameter X(v), lower Y(v). Y can have upward jumps."""
        A,B,H,D,j=self.scales
        gate=self.gate
        def X(v,y):
            return y-(1-B)*v-j-(1-B)*D
        def Y1(v,y):
            return v-(1-A)*y+j+(1-A)*D
        def Y2(v,y):
            return ((1-B)*v-(1-A)*y+(2-A-B)*j+(1-A)*(1-B)*D)/H
        high=compact((v,X(v,y)) for v,y in knots)
        low=[]
        for (a,b),(c,d) in zip(knots,knots[1:]):
            ts={R(0),R(1)}
            if H:
                f,g=Y1(a,b)-Y2(a,b),Y1(c,d)-Y2(c,d)
                if f*g<0:
                    ts.add(f/(f-g))
                if gate is not None:
                    f,g=b-a-gate,d-c-gate
                    if f*g<0:
                        ts.add(f/(f-g))
            ts=sorted(ts)
            def point(t):
                return a+(c-a)*t,b+(d-b)*t
            for r,s in zip(ts,ts[1:]):
                u,w=point((r+s)/2)
                active=H and (gate is None or w-u<gate) and Y2(u,w)>Y1(u,w)
                law=Y2 if active else Y1
                for t in (r,s):
                    v,y=point(t)
                    x=law(v,y)
                    if x>X(v,y):
                        raise ArithmeticError("Infeasible single-pair constraint")
                    # Inverse graph. A jump in Y becomes a horizontal piece.
                    low.append((x,v))
        inv=compact(low)
        if high[-1][1]>inv[-1][0]:
            inv=compact((*inv,(high[-1][1],knots[-1][0])))
        return high,inv

    def step(self,knots):
        """One more specimen. Input ends at first saturation at fixed b."""
        if len(knots)==1:
            return knots, None
        high,inv=self.boundaries(knots)
        costs=suffix_min(high)
        cutoff=compose(inv,costs)
        new=list(compose(knots,cutoff))
        if new[-1][1]!=knots[-1][1]:
            raise ArithmeticError("Lost right endpoint")
        while len(new)>1 and new[-2][1]==new[-1][1]:
            new.pop()
        if any(not 0 <= d-b <= c-a for (a,b),(c,d) in zip(new,new[1:])):
            raise ArithmeticError("Bad reach slope")
        return tuple(new),costs

    def decide(self,a,b,n,width):
        """Sharp yes/no for requested worst-case diameter. May skip surplus trials."""
        a,b=self.validate(a,b)
        d=tolerance(width)
        if type(n) is not int or n<0:
            raise ValueError("Expected nonnegative integer budget")
        if b-a<=d:
            return Schedule(d,True)
        if n==0 or d<self.limit(a,b):
            return Schedule(d,False)
        # A strict reduction requires an interval wider than twice the mismatch.
        v,y=a+self.mismatch,b-self.mismatch
        inner=d-2*self.mismatch
        knots=((R(0),inner),(y-inner,y))
        for _ in range(n):
            knots,costs=self.step(knots)
            if knots[-1][0]<=v:
                x=min(ev(costs,v),self.L*(self.target-self.meter.drift))
                return Schedule(d,True,self.target-x/self.L)
        return Schedule(d,False)

    def budget(self,a,b,n,steps=24):
        """Certified infimum bracket. Upper includes an implementable first start."""
        a,b=self.validate(a,b)
        if type(steps) is not int or steps<0:
            raise ValueError("Bad refinement count")
        low=self.limit(a,b)
        high=self.decide(a,b,n,low)
        if high.passes:
            return low,high
        high=Schedule(b-a,True)
        for _ in range(steps):
            at=self.decide(a,b,n,(low+high.width)/2)
            if at.passes:
                high=at
            else:
                low=at.width
        return low,high
