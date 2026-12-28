"""Exact rational timing for two simultaneous recovery histories (no device control)."""
from dataclasses import dataclass
from fractions import Fraction as R
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/"variation"))
from planner import Band, Meter, Trial, observe, Game, num


@dataclass(frozen=True)
class Pair:
    L: R
    T: R
    cap: R
    low: R
    high: R
    slow: R
    fast: R
    mismatch: R = R(0)
    delay: R = R(0)

    def __post_init__(self):
        for name in self.__dataclass_fields__:
            object.__setattr__(self,name,num(getattr(self,name)))
        if not (0 < self.L < self.slow <= self.fast and self.cap > 0 and
                0 <= self.low <= self.high <= self.cap and self.delay >= 0 and
                self.mismatch >= 0 and self.T >= 0 and self.L*self.T >= self.A*self.b):
            raise ValueError("Check target, time, meter or specimen model")

    @property
    def A(self):
        return self.L/self.slow

    @property
    def B(self):
        return self.L/self.fast

    @property
    def pad(self):
        return min(self.high-self.low,2*self.mismatch)

    @property
    def a(self):
        return self.low+self.pad/2

    @property
    def b(self):
        return self.high-self.pad/2

    @property
    def rho(self):
        return self.L*self.delay

    @property
    def prior(self):
        return Band(self.L,self.cap,((self.T,self.low),),((self.T,self.high),))

    @property
    def meter(self):
        return Meter(self.slow,self.fast)

    def trial(self,x):
        return Trial(self.T-x/self.L,self.meter)

    def age(self,x):
        return None if x is None else self.T-x/self.L

    def condition(self,report,prior=None):
        """Return the complete reference posterior. The report includes its trial."""
        if prior is None:
            prior = self.prior
        if (prior.speed,prior.cap)!=(self.L,self.cap):
            raise ValueError("Prior is expressed in different units or bounds")
        if report.trial.meter != self.meter:
            raise ValueError("Wrong meter")
        return observe(prior,report.trial,report.charge,self.mismatch,report.end,0)


@dataclass(frozen=True)
class Report:
    trial: Trial
    charge: R
    end: R

    def __post_init__(self):
        for k in ("charge","end"):
            object.__setattr__(self,k,num(getattr(self,k)))
        t = self.end-self.trial.start
        m = self.trial.meter
        if not (t>=0 and m.slow*t<=self.charge<=m.fast*t):
            raise ValueError("Inconsistent end, charge or start")


@dataclass(frozen=True)
class Prices:
    prior: R
    one: R
    serial: R
    ordered: R
    fixed: R
    ordinary: R
    pilot: R

    @property
    def optimum(self):
        return min(self.ordinary,self.pilot,self.fixed)

    @property
    def mode(self):
        if self.optimum == self.prior:
            return "unresolved"
        if self.optimum == self.fixed:
            return "fixed"
        if self.optimum == self.ordinary:
            return "ordinary"
        return "pilot"


def prices(g):
    """Full diameters including specimen error. Smaller is better."""
    a,b,A,B = g.a,g.b,g.A,g.B
    w,u,rho = b-a,g.pad,g.rho
    floor = (A-B)*b/(2-B)
    one = (A*b-B*a)/2
    free = (A*(A-B+A*B)*b+B*(A-B-A*B)*a)/(2*(A+B))
    ordered = (A*A*b+(A-B-A*B)*a)/(2+A)
    fixed = (A*A*b-B*B*a)/(A*(2-B)+2*B)
    ordinary = (A*b*(A*A+A*B-B*B)+B*B*rho)/(A*((2-B)*(A+B)+2*B))
    early = (A*A*(A+B)*b+A*B*rho-B*(B-A+A*B)*a)/(A*(2*A+B)+2*B)
    top = ((A*A+A-B)*b+B*rho)/(2+2*A-B)
    first = (A*(A+B)*b+B*(rho-g.L*g.T))/(2*A+B)

    def full(d):
        return u+min(w,max(floor,d))

    return Prices(w+u,full(one),full(free),full(ordered),full(fixed),
                  full(max(ordered,ordinary)),full(max(ordered,early,top,first)))


def allowable(g,d):
    """Smallest x and largest x that leave an unrestricted second step."""
    a,b,A,B = g.a,g.b,g.A,g.B
    return A*b-d, min(g.L*g.T,(2*d+(B-A+A*B)*a)/A,
                      b-(1-B)*(A*b-2*d)/B)


def readiness(g,x,d):
    """Latest needed x2 versus largest common x2 before feedback."""
    a,b,A,B = g.a,g.b,g.A,g.B
    return (min(A*b-d,A*(x-(1-B)*d)/B-d),
            max(B*a+d,(B*(x-g.rho)+A*d)/(A+B)))


@dataclass(frozen=True)
class Design:
    g: Pair
    width: R
    mode: str
    x: R | None
    fallback: R | None

    @property
    def first_age(self):
        return self.g.age(self.x)

    @property
    def fallback_age(self):
        return self.g.age(self.fallback)

    def second(self,report):
        """Offline replay. An absent or late result means use the default age.

        A late report is still used when bounding the final target. A return
        of None means no more observations are needed in this model.
        """
        g = self.g
        if self.x is None:
            return None
        if report is None:
            return self.fallback_age
        if report.trial != g.trial(self.x):
            raise ValueError("Wrong initial trial")
        state = g.condition(report).limits(g.T)
        if self.mode == "fixed" or report.end+g.delay >= self.fallback_age:
            return self.fallback_age
        if state.high-state.low <= self.width:
            return None
        d = self.width-g.pad
        z,y = state.low+g.mismatch,state.high-g.mismatch
        x2 = min(g.B*z+d,self.fallback)
        if x2 < g.A*y-d:
            raise ArithmeticError("Second trial cannot resolve interval")
        return g.age(x2)


def plan(g):
    v = prices(g)
    if v.mode == "unresolved":
        return Design(g,v.prior,v.mode,None,None)
    A,B,a,b = g.A,g.B,g.a,g.b
    d = v.optimum-g.pad
    low,high = allowable(g,d)
    x = low if v.mode!="pilot" else ((A+B)*low-A*d)/B + g.rho
    needed,f = readiness(g,x,d)
    if v.mode=="fixed":
        f = B*a+d
    if not (low<=x<=high and needed<=f<=x):
        raise ArithmeticError("Inconsistent design")
    return Design(g,v.optimum,v.mode,x,f)
