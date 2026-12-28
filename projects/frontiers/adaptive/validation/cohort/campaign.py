"""Offline scheduling and complete synthetic cell histories for the Li-S scaling."""
from dataclasses import dataclass
from functools import lru_cache
from fractions import Fraction as R
from random import Random

from stagger import Pair,Setting,choose,bracket,span,num
import lithium


@lru_cache
def zhang(quantum=0,lag=0,stamp=30,current=R("6.8")):
    """Conservatively add half the command spacing to the timing uncertainty."""
    current=num(current)
    if current<0 or quantum<0 or lag<0:
        raise ValueError("Need nonnegative uncertainty and latency")
    drift,charge,u=R(120+quantum,7200),R(".010"),R(".032")
    T=R("5.5")
    data=lithium.data(R(".005"),R(".110"))
    band=lithium.prior(data,u)
    v=band.limits(T)
    slow,fast=R(".68")-current/1000,R(".68")+current/1000
    g=Pair(band.speed,T,band.cap,v.low,v.high,slow,fast,u,R(lag,3600))
    return Setting(g,drift,charge,R(".100"),R(stamp,3600)),band


def orders(n,k):
    if k==1:
        yield (n,)
        return
    for a in range(1,n-k+2):
        for tail in orders(n-a,k-1):
            yield (a,)+tail


def shortest(q,n,k):
    """Best spacing bound within the stated common-slack family at k groups."""
    best=None
    minslack=q.d-q.D
    for order in orders(n,k):
        minspan=span(q,(minslack,)*(k-1))
        if best and best[0]==minspan:
            break
        lo,hi=bracket(q,order)
        if hi is not None:
            trial=(span(q,(hi,)*(k-1)),order,lo,hi)
            if best is None or trial<best:
                best=trial
    return best


@dataclass(frozen=True)
class Campaign:
    """Fixed spacing, round the nominal command on each branch."""
    stages: tuple
    seconds: int
    lag_s: int = 60
    tick_s: int = 1
    current_mA: R = R("6.8")

    def __post_init__(self):
        object.__setattr__(self,"current_mA",num(self.current_mA))
        if type(self.tick_s) is not int or self.tick_s<1:
            raise ValueError("Need a positive grid in seconds")
        if not self.stages or type(self.seconds) is not int or self.seconds<0:
            raise ValueError("Invalid order or gap")
        if not self.next_starts(0,self.prior):
            raise ValueError("Insufficient budget")

    @property
    def model(self):
        return zhang(self.tick_s,self.lag_s,30,self.current_mA)[0]

    @property
    def prior(self):
        return zhang()[1]

    @property
    def slack(self):
        q=self.model
        return q.pair.L*R(self.seconds-self.lag_s,3600)-q.maxlead

    @property
    def decision_age(self):
        return self.model.pair.T+self.slack/self.model.pair.L+R(self.lag_s,3600)

    def next_starts(self,i,band):
        """Return (model age h*, issued age in whole seconds) pairs.

        The caller must keep h* for the update. Its uncertainty includes
        rounding. Set up distinct origins i*seconds from the first origin.
        """
        rest=self.stages[i:]
        starts=choose(self.model,rest,(self.slack,)*(len(rest)-1),band)
        if starts is None:
            raise ArithmeticError("Uncertified branch")
        out=tuple((s,self.tick_s*round(3600*s/self.tick_s)) for s in starts)
        if i and any(R(sec-60,3600)+R(self.seconds,3600)<self.decision_age
                     for _,sec in out):
            raise ArithmeticError("Impossible commitment")
        return out

    def advance(self,i,band,starts,reports):
        """Use readings available at the deadline. Do not use late data later."""
        if starts!=self.next_starts(i,band):
            raise ValueError("Wrong batch or prior")
        s=None if i==len(self.stages)-1 else self.slack
        return self.model.update(band,[h for h,_ in starts],reports,s)


@lru_cache
def campaigns():
    return (Campaign((1,)*5,88*60),Campaign((2,1,1,1),95*60),
            Campaign((2,)*3,98*60),Campaign((2,)*3,97*60),
            Campaign((2,2,3),88*60),Campaign((5,5),91*60),Campaign((4,7),88*60),
            Campaign((1,1,1,1),87*60,current_mA=1),
            Campaign((1,2,1,1),91*60,tick_s=60,current_mA=1),
            Campaign((2,2,2),90*60,tick_s=60,current_mA=1),
            Campaign((4,6),88*60,tick_s=60,current_mA=1))


@dataclass(frozen=True)
class World:
    target: R
    slope: R

    def value(self,h,shift=R(0),rate=None):
        """Level at h, or delivered charge to a first stop from h.

        On every affine piece, solve q = intercept + slope*(h + q/r).
        Taking min/max outside the root preserves order of these operations
        because all the residuals are strictly decreasing.
        """
        q,b=zhang()
        g=q.pair
        if not (g.low<=self.target<=g.high and 0<=self.slope<=g.L and
                abs(shift)<=g.mismatch and (rate is None or rate>g.L)):
            raise ValueError("Inconsistent trajectory")
        def root(x,y,z):
            return (y+shift+z*(h-x))/(1 if rate is None else 1-z/rate)
        low=max([shift]+[min(y+shift,root(t,y,g.L)) for t,y in b.floors])
        high=min([g.cap+shift]+[max(y+shift,root(t,y,g.L)) for t,y in b.roofs])
        raw=root(g.T,self.target,self.slope)
        return min(g.cap,max(R(0),min(high,max(low,raw))))

    def check_history(self):
        g=zhang()[0].pair
        for obs in lithium.data(R(".005"),R(".110")):
            least=self.value(obs.hours,-g.mismatch,obs.rate)
            most=self.value(obs.hours,g.mismatch,obs.rate)
            q=min(most,max(least,obs.observed))
            end=obs.hours+q/obs.rate
            offset=q-self.value(end)
            if not (obs.low<=q<=obs.high and self.value(obs.hours,offset,obs.rate)==q):
                raise ArithmeticError("Historical reading disagrees with trajectory")


def order_name(stages):
    return '+'.join(map(str,stages))


def simulate(c,case):
    """Deterministic corner and interior cases. Return all committed tests."""
    model,band=c.model,c.prior
    g=model.pair
    rng=Random(76319+case)
    t=R(case%11,10)
    target=g.low+(g.high-g.low)*t
    w=World(target,(case//11%3)*g.L/2)
    w.check_history()
    rows=[]
    for i in range(len(c.stages)):
        commands=c.next_starts(i,band)
        if not commands:
            break
        stage=[]
        reports=[]
        final=i+1==len(c.stages)
        for j,(h,s) in enumerate(commands):
            def edge(d):
                return (-d,d,d*R(rng.randrange(-10,11),10))[rng.randrange(3)]
            shift=edge(g.mismatch)
            start=(s+edge(R(60)))/3600
            rate=R(".68")+edge(c.current_mA/1000)
            delivered=w.value(start,shift,rate)
            end=start+delivered/rate
            if delivered!=w.value(end,shift):
                raise ArithmeticError("Failed to reconstruct the first stop")
            charge,stamp=delivered+edge(model.error),end+edge(model.stamp)
            receive=end+g.delay
            returned=final or receive<=c.decision_age
            reports.append((charge,stamp) if returned else None)
            stage.append([case,order_name(c.stages),c.seconds,c.tick_s,c.current_mA,i,j,w.target*1000,w.slope,
                          c.seconds*i,s,start*3600,rate*1000,shift*1000,
                          delivered*1000,charge*1000,end*3600,stamp*3600,
                          receive*3600,None if final else c.decision_age*3600,
                          int(returned)])
        band=c.advance(i,band,commands,tuple(reports))
        prior=band.limits(g.T)
        if not prior.low<=w.target<=prior.high:
            raise ArithmeticError("Lost the true reference")
        rows.extend(r+[prior.low*1000,prior.high*1000] for r in stage)
    if prior.high-prior.low>model.goal:
        raise ArithmeticError("Failed to attain the goal")
    return rows
