"""F16. Taper timing and model checks. Seconds, amperes, volts, ohms."""
from dataclasses import dataclass
from fractions import Fraction as Q
from math import exp, log, lcm, isfinite


@dataclass(frozen=True)
class Point:
    t: float
    i: float
    v: float


@dataclass(frozen=True)
class Span:
    h: Point
    m: Point
    l: Point

    def __post_init__(self):
        if not self.h.t < self.m.t < self.l.t or not self.h.i > self.m.i > self.l.i > 0:
            raise ValueError('unordered CV measurements')
        if not all(4.15<=x.v<=4.25 and isfinite(x.t) and isfinite(x.i) for x in (self.h,self.m,self.l)):
            raise ValueError('outside CV voltage range')

    @property
    def duration(self):
        return self.l.t-self.h.t

    def tau(self, sign=0, di=.005, dt=1.):
        """sign ±1 gives independent errors that minimize/maximize the time scale."""
        num=self.duration + sign*2*dt
        den=log((self.h.i-sign*di)/(self.l.i+sign*di))
        if min(num,den)<=0:
            raise ValueError('span too short')
        return num/den


def relative_clock(ref,cur,g=0.,amin=1.,di=.005,dv=.003,dt=1.,dr=.05):
    """Upper bound on relative time scale if currents follow a common log-convex decay.

    g in siemens. None indicates endpoint ordering not proved. Lower amplitude
    ratio amin and independent errors on selected endpoints, not their selection.
    """
    g0,g1=g/(1+dr),g/(1-dr)
    for a,b in ((ref.h,cur.h),(ref.l,cur.l)):
        if b.i+di-g0*(b.v-dv)>amin*(a.i-di):
            return None
    # An affine-fractional ratio takes its minimum at an endpoint.
    ratios=[]
    for u in (g0,g1):
        x,y=cur.h.i-di-u*(cur.h.v+dv),cur.l.i+di-u*(cur.l.v-dv)
        if not x>y>0:
            return None
        ratios.append(x/y)
    return (cur.duration+2*dt)/log(min(ratios))/ref.tau(-1,di=di,dt=dt)


def inequality(a,b,c,lam):
    """Sufficient strict test for b > a**(1-lam)*c**lam. Positive rationals."""
    if not a>=c>0 or not b>0 or not 0<=lam<=1:
        raise ValueError('invalid log chord')
    if lam.denominator>10000:  # round toward the larger endpoint
        lam=Q((lam*10000)//1,10000)
    n,m=lam.denominator,lam.numerator
    if (log(float(b))-(1-float(lam))*log(float(a))-float(lam)*log(float(c))) < -1.e-10:
        return False   # early inconclusive return only
    scale=lcm(a.denominator,b.denominator,c.denominator)
    return int(scale*b)**n > int(scale*a)**(n-m)*int(scale*c)**m


def curve_rejected(span,ohms,stress=True):
    """Prove violation of a single-taper log-convex current, or return False.

    ohms=0 denotes no bypass. Decimal rational endpoints, simultaneous resistance
    interval and independent observation errors. Bisect uncertainty at most 4 times.
    """
    def exact(f):
        return Q(str(f))
    a,b,c=span.h,span.m,span.l
    di,dv,dt,dr=(Q(5,1000),Q(3,1000),1,Q(1,20)) if stress else (0,0,0,0)
    if min(b.t-a.t,c.t-b.t)<=2*dt:
        return False
    lam=(exact(b.t)-exact(a.t)-2*dt)/(exact(c.t)-exact(a.t))
    def prove(g0,g1,depth):
        def hi(z):
            return exact(z.i)+di-g0*(exact(z.v)-dv)
        low=exact(b.i)-di-g1*(exact(b.v)+dv)
        if hi(a)>=hi(c)>0 and low>0 and inequality(hi(a),low,hi(c),lam):
            return True
        if depth==0 or g0==g1:
            return False
        mid=(g0+g1)/2
        return prove(g0,mid,depth-1) and prove(mid,g1,depth-1)
    if not ohms:
        return prove(0,0,0)
    return prove(Q(1,ohms)/(1+dr),Q(1,ohms)/(1-dr),4)


def observables(ref,cur):
    """Unlabelled taper readings only. No resistance, filename or schedule."""
    ratio=cur.tau()/ref.tau()
    low=cur.tau(-1)/ref.tau(1)
    high=cur.tau(1)/ref.tau(-1)
    z=exp(-cur.duration/ref.tau())
    # g solving a transferred single-exponential model at these two samples
    apparent=1000*(cur.l.i-z*cur.h.i)/(cur.l.v-z*cur.h.v)
    return dict(tau_s=cur.tau(),ratio=ratio,ratio_low=low,ratio_high=high,
                duration_s=cur.duration,relative_duration=cur.duration/ref.duration,
                single_mS=apparent)


def diagnostic(ref,cur,ohms):
    """Append model falsification tests. Their use of labels is retrospective."""
    g=1/ohms if ohms else 0.
    nominal=relative_clock(ref,cur,g,di=0,dv=0,dt=0,dr=0)
    return dict(**observables(ref,cur),scale_nominal=nominal,
                scale_upper=relative_clock(ref,cur,g),
                scale_if95=relative_clock(ref,cur,g,amin=.95),
                violates=int(curve_rejected(cur,ohms,False)),
                violates_stress=int(curve_rejected(cur,ohms)))
