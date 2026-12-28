"""Research monitor for one fixed bath, no plant outputs.

Condition: release by t is a nonnegative mixture of irreversible first-order
processes, with total inventory <= T. No feedback decision is implied if the
chemical model, assay bounds or time origin are invalid.
"""
from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations, product
from math import sqrt, log1p, expm1, isfinite, lcm


class Inconsistent(ValueError):
    """A precondition or necessary release-history test failed."""


def require(ok,msg):
    if not ok:
        raise Inconsistent(msg)


def pair_lower(s,t,H,T,A,B):
    """Sharp infimum F(t)/F(H) from two independent cumulative boxes.

    Float analytical sensitivity calculation. Returns (share, A*, B*, F(H)*).
    """
    a0,a1=A
    b0,b1=B
    require(all(isfinite(x) for x in (s,t,H,T,a0,a1,b0,b1))
            and 0<s<t<H and 0<T and 0<=a0<=a1 and 0<b0<=b1 and a0<=T,
            'pair input')
    def homogeneous(x,exponent):
        return -T*expm1(exponent*log1p(-x/T)) if x<T else T
    a1=min(T,a1)
    low,high=max(a0,b0),min(b1,homogeneous(a1,t/s))
    # Cap this tolerance at roundoff in the input values, with no use for hardware.
    require(low<=high+1e-12*T,'incompatible pair')
    high=max(low,high)
    switch=homogeneous(a0,t/s)
    v=(H-s)/(t-s)
    def upper(a,b):
        return b-(T-b)*expm1((v-1)*log1p((a-b)/(T-a))) if b<T else T
    def derivative(b):
        return upper(a0,b)-b*v*((T-b)/(T-a0))**(v-1) if a0<T else T
    if low>=switch:
        b=low
    else:
        lo,hi=low,min(high,switch)
        for _ in range(75):
            mid=(lo+hi)/2
            if derivative(mid)>=0:
                hi=mid
            else:
                lo=mid
        b=(lo+hi)/2
    a=max(a0,homogeneous(b,s/t))
    u=upper(a,b)
    return b/u,a,b,u


def check_prefix(points):
    """Low-cost necessary conditions on *all* (time,lo,hi) prefix boxes.

    Returns first diagnostic, or 'pass'. Not sufficient for the model.
    """
    require(len(points)>=2 and all(0<x and 0<=l<=u and all(map(isfinite,(x,l,u)))
                                   for x,l,u in points)
            and all(b[0]>a[0] for a,b in zip(points,points[1:])),'prefix input')
    points=[(0,0,0),*points]
    for a,b in combinations(points,2):
        if a[1]>b[2]:
            return 'decrease'
    for a,b,c,d in combinations(points,4):
        if b[0]-a[0]==c[0]-b[0]==d[0]-c[0]:
            if max(0,c[1]-b[2])**2>(b[2]-a[1])*(d[2]-c[1])+1e-12:
                return 'increment_moment'
    # Same check on three equal-spaced positive times when the preceding
    # accumulation was not observed. Nonnegativity bounds that increment by b.
    for b,c,d in combinations(points[1:],3):
        if b[0]>=c[0]-b[0]==d[0]-c[0]:
            if max(0,c[1]-b[2])**2>b[2]*(d[2]-c[1])+1e-12:
                return 'increment_moment'
    for a,b,c in combinations(points,3):
        if (b[0]-a[0])*(c[1]-a[1])>(c[0]-a[0])*(b[2]-a[1])+1e-12:
            return 'concavity'
    return 'pass'


def Q(v):
    # Printed decimal convention, not a conversion of binary representation.
    return Fraction(str(v))


@dataclass(frozen=True)
class Calibration:
    # reading y = g * true + b + delta where |delta| <= err * y.
    # g and b are shared across all cumulative samples of one element.
    err: float = 0
    gain: float = 0
    blank: float = 0

    def corrected_corners(self,values):
        e,d,b=map(Q,(self.err,self.gain,self.blank))
        require(0<=e<1 and 0<=d<1 and b>=0,'calibration')
        values=tuple(map(Q,values))
        require(values and min(values)*(1-e)>b,'blank or zero')
        bounds=[(1-u,1+u) if u else (Q(1),) for u in [d]+[e]*len(values)]
        for g,*errors in product(*bounds):
            for z in ((-b,b) if b else (0,)):
                yield tuple((v*f-z)/g for v,f in zip(values,errors))


def roots_coeff(T,A,B,C):
    """x^2 - alpha*x + beta for matching two-node quadrature.

    All arguments and operations rational. Degenerate rank-one signals abstain.
    """
    u,v,w=T-A,T-B,T-C
    det=T*v-u*u
    require(T>0 and 0<A<=B<=C<=T and det>0,'outside design domain')
    # PSD localizing matrices for x and (1-x). Equalities allow 0 or 1.
    require(u*w>=v*v and A*(C-B)>=(B-A)**2,'unrealizable moments')
    return (T*w-u*v)/det,(u*w-v*v)/det


def witness(T,prefix):
    """Return float nodes x and masses reproducing a three-observation prefix."""
    T=Q(T)
    A,B,C=map(Q,prefix)
    a,b=roots_coeff(T,A,B,C)
    y=(float(a)+sqrt(float(a*a-4*b)))/2
    x=float(b)/y
    m=(float(T)*y-float(T-A))/(y-x)
    return (x,m),(y,float(T)-m)


def minorant(alpha,beta,N):
    """Exact polynomial x**N modulo (x**2 - alpha*x + beta)**2."""
    require(isinstance(N,int) and 4<=N<=48,'integer horizon 4..48')
    c0,c1,c2,c3=0,0,0,1
    for _ in range(3,N):
        c0,c1,c2,c3=(-beta**2*c3, c0+2*alpha*beta*c3,
                     c1-(alpha**2+2*beta)*c3,c2+2*alpha*c3)
    return c0,c1,c2,c3


def ratio_certificate(T,abc,p):
    """Certified upper bound F(H)/F(3h), assuming admissibility."""
    return (T*(1-sum(p))+sum(a*b for a,b in zip(abc,p[1:])))/abc[2]


def three_lower(T,readings,cal=Calibration(),N=12):
    """Share guaranteed at time 3h relative to time N*h.

    Uses rational bounds and reports if tightness is certified with an
    admissible matching witness. A feasible center is required as a guard.
    """
    require(len(readings)==3,'need observations h,2h,3h')
    T=Q(T)
    anchor=tuple(map(Q,readings))
    corners=list(cal.corrected_corners(readings))
    return _certificate(T,anchor,corners,N)


def _max_ratio(T,corners,p):
    # Clear denominators and compare cross-products, reducing only the winner.
    coef=[T*(1-sum(p)),*p[1:]]
    scale=lcm(*(f.denominator for f in coef))
    z,u,v,w=[int(f*scale) for f in coef]
    best=None
    for x in corners:
        d=lcm(*(f.denominator for f in x))
        a,b,c=[f.numerator*(d//f.denominator) for f in x]
        require(c>0,'nonpositive cumulative amount')
        val=d*z+u*a+v*b+w*c
        if best is None or val*best[1]>best[0]*c or (val*best[1]==best[0]*c and x>best[2]):
            best=(val,c,x)
    value,denom,x=best
    return Fraction(value,denom*scale),x


def _certificate(T,anchor,corners,N):
    """Any input model with affine or multiaffine corner extremizers."""
    best=Q(0)
    seen=set()
    # Every iteration is a valid upper polynomial. Try tightening at the
    # maximizing corner, which may itself be outside the feasible data set.
    while anchor not in seen:
        try:
            a,b=roots_coeff(T,*anchor)
        except Inconsistent:
            if seen:
                break
            raise
        seen.add(anchor)
        p=minorant(a,b,N)
        inv,extreme=_max_ratio(T,corners,p)
        require(inv>=1,'unexpected polynomial inequality')
        best=max(best,1/inv)
        if extreme==anchor or inv==ratio_certificate(T,anchor,p):
            return best,True
        anchor=extreme
    return best,False


def assess(times,W,Lend,T,cal_W,cal_L,H,delay,*,qualified,R_cap=100):
    """Conditional screen only. All amounts in µmol per gram of dry feed.

    qualified must represent separate release, inventory, closure, process
    and time checks. For delay > 0 qualification includes concavity of total Li.
    """
    require(qualified is True,'unqualified controls')
    h=Q(times[0]) if times else 0
    require(h>0 and tuple(map(Q,times))==(h,2*h,3*h) and Q(H)%h==0
            and 0<=Q(delay)<=Q(H)-3*h and Q(R_cap)>=0,'clock or cap')
    share,tight=three_lower(T,W,cal_W,int(Q(H)/h))
    L_high=max(x[0] for x in cal_L.corrected_corners([Lend]))
    W_low=min(x[-1] for x in cal_W.corrected_corners(W))
    R_high=L_high*(1+Q(delay)/(3*h))-2*W_low
    eligible=share>=Q('.95') and R_high<=Q(R_cap)
    return share,tight,R_high,eligible


@dataclass(frozen=True)
class Liquor:
    """Repeated five-minute contacts. Liquid volumes in mL/g feed."""
    fresh: float = 5
    held: float = .25
    fresh_error: float = 0
    held_error: float = 0

    def corners(self):
        v,h,a,b=map(Q,(self.fresh,self.held,self.fresh_error,self.held_error))
        require(a>=0 and b>=0 and h>=b and h+b<v-a,'volume bounds')
        return product(*([(v-a,v+a) if a else (v,)]*3+[(h-b,h+b) if b else (h,)]*2))

    def center(self):
        return (Q(self.fresh),)*3+(Q(self.held),)*2

    def report(self,totals):
        """Nominal bench readouts in mM given exact cumulative amounts in µmol/g."""
        a,b,c=map(Q,totals)
        v,h=map(Q,(self.fresh,self.held))
        c1=a/v
        c2=(b-a+h*c1)/(v+h)
        c3=(c-b+h*c2)/(v+h)
        require(min(c1,c2,c3)>0,'simulated blank')
        return c1,c2,c3


def cumulative(c,vols):
    v1,v2,v3,h1,h2=vols
    a,b,d=c
    n=v1*a
    m=n+v2*b+h1*(b-a)
    return n,m,m+v3*d+h2*(d-b)


def repeated_assess(W,L,liquor,T,cal_W,cal_L,*,qualified,R_cap=100):
    """After three equal stages, against twelve *identical* stages.

    Inputs W,L are paired stage-end mM, not increments or cumulative amounts.
    No contact between stages is presumed. No control output.
    """
    require(qualified is True and len(W)==len(L)==3 and Q(R_cap)>=0,
            'unqualified or missing inputs')
    wc=list(cal_W.corrected_corners(W))
    lc=list(cal_L.corrected_corners(L))
    vols=list(liquor.corners())
    totals=[cumulative(c,v) for c,v in product(wc,vols)]
    anchor=cumulative(tuple(map(Q,W)),liquor.center())
    share,tight=_certificate(Q(T),anchor,totals,12)
    # All concentration coefficients in the final total are positive at all volumes.
    # Simultaneously maximizing Li and minimizing W is possible at common volumes.
    high=tuple(map(max,zip(*lc)))
    low=tuple(map(min,zip(*wc)))
    r=max(cumulative(high,v)[2]-2*cumulative(low,v)[2] for v in vols)
    return share,tight,r,share>=Q('.95') and r<=Q(R_cap)


@dataclass(frozen=True)
class Dilution(Liquor):
    """Matched-liquid reference, signal uncertainty includes any non-ideal transfer.

    Concentration ratio next/previous = h/(h+v) only under validated recovery.
    Tracer relative error tau per reading gives conservative independent boxes.
    """
    tau: float = 0

    def corners(self):
        v,h,a,b,t=map(Q,(self.fresh,self.held,self.fresh_error,self.held_error,self.tau))
        require(a>=0 and b==0 and 0<=t<1 and h>0 and v-a>0,'tracer input')
        y=h/(h+v)
        r=(1+t)/(1-t)
        require(y*r<1,'tracer denominator')
        # Bounds are relaxed separately, even for adjacent ratios.
        ratio=(y/r,y*r) if t else (y,)
        d=[x/(1-x) for x in ratio]
        require(max(d)*(v+a)<v-a,'zero filtrate')
        for a1,a2,a3,k1,k2 in product(*([(v-a,v+a) if a else (v,)]*3+[d]*2)):
            yield a1,a2,a3,a2*k1,a3*k2
