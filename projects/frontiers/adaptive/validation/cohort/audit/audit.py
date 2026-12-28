"""Direct rational projection for two common-origin recovery tests.

No formulas for the optimal width or actions. Uses the repository's
general Fourier-Motzkin engine. See README for observation assumptions.
"""
from dataclasses import dataclass
from fractions import Fraction as R
from functools import lru_cache
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/"check"))
from enumerate_lp import basis, eliminate, Row


@dataclass(frozen=True)
class Trial:
    low: R
    high: R
    cap: R
    rate_min: R
    rate_max: R
    slope: R
    target: R
    lag: R=0
    spread: R=0

    def __post_init__(self):
        for k,x in vars(self).items():
            if isinstance(x,float):
                raise ValueError("Pass strings or fractions")
            object.__setattr__(self,k,R(x))
        if not 0<=self.low<=self.high<=self.cap or not 0<self.slope<self.rate_min<=self.rate_max:
            raise ValueError("Bad interval or rates")
        if min(self.lag,self.target,self.spread)<0:
            raise ValueError("Invalid tolerance")

    @property
    def rates(self):
        return self.slope/self.rate_min,self.slope/self.rate_max


def generate_failures(t):
    """Existence of a first report making this (w,x,f) strategy lose.

    Variables w full width, x nominal first lead, f fallback lead,
    q actual first stop charge, p elapsed delivery time scaled by slope.
    Outputs a union of open/closed polytopes by eliminating q,p.
    """
    one,w,x,f,q,p=basis(6)
    A,B=t.rates
    u=one*t.spread
    time_left=x-p-one*(t.slope*t.lag)
    common=[(v,False) for v in (q,one*t.cap-q,p-q*B,q*A-p)]
    for early in (True,False):
        delta=x-p
        floors=(one*t.low,q-u if early else q-u+delta)
        ceilings=(one*t.high,q+u+delta if early else q+u)
        run=common+[(delta if early else delta*(-1),False)]
        run.extend((z-y-w,True) for y in floors for z in ceilings)
        # If unresolved, the second lead must lie between the following
        # min and max of possible action bounds on the posterior interval.
        lower=[(z-u)*A-w+u*2 for z in ceilings]
        upper=[(y+u)*B+w-u*2 for y in floors]
        for which,forms in enumerate((
                [l-h for l in lower for h in upper],
                [l-bound for l in lower for bound in (f,time_left)],
                [f-h for h in upper]+[f-time_left])):
            bad=eliminate(run+[(v,True) for v in forms],3)
            if bad is not None:
                yield which,bad


@lru_cache(maxsize=16)
def failures(t):
    return tuple(generate_failures(t))


def bad_leads(t):
    """Project out f. Two open bad rays can leave one feasible point."""
    groups=[[],[],[]]
    for k,poly in failures(t):
        groups[k].append(poly)
    for k,group in enumerate(groups):
        for poly in group:
            for (_,_,_,c),strict in poly:
                if c and (not strict or k==0 or (k==1 and c>0) or (k==2 and c<0)):
                    raise ArithmeticError("Unexpected fallback geometry")
    for direct in groups[0]:
        yield [(Row(row[:3]),e) for row,e in direct]
    for low in groups[1]:
        # No f<=x works if x itself is too small.
        yield [(Row((c,w,x+f)),e) for (c,w,x,f),e in low]
        for high in groups[2]:
            conflict=eliminate(low+high,2)
            if conflict:
                yield conflict


def envelope(poly, upper):
    """Return (left,right,slope,intercept) pieces of one min of lines."""
    ends=[R(0),upper]
    lines={}
    for (c,w,x),strict in poly:
        if not w:
            if strict:
                raise ValueError("Unexpected strict guard")
            if x>0:
                ends[0]=max(ends[0],-c/x)
            elif x<0:
                ends[1]=min(ends[1],-c/x)
            elif c<0:
                return
        else:
            if not (w<0 and strict):
                raise ValueError("Unexpected failure direction")
            m,k=-x/w,-c/w
            if m not in lines or k<lines[m]:
                lines[m]=k
    a,b=ends
    if b<a:
        return
    hull=[]
    for m in sorted(lines,reverse=True):
        k=lines[m]
        start=a
        while hull:
            previous,slope,bias=hull[-1]
            cross=(k-bias)/(slope-m)
            if cross>previous:
                start=cross
                break
            hull.pop()
        if start<=b:
            hull.append((start,m,k))
    for i,(x,m,k) in enumerate(hull):
        yield x,b if i+1==len(hull) else hull[i+1][0],m,k


def optimum(t):
    """Minimize the upper envelope of the affine pieces over all first leads."""
    width=t.high-t.low
    if width<=2*t.spread:
        return width,R(0),R(0)
    end=t.target*t.slope
    parts=[(R(0),end,R(0),2*t.spread)]
    for poly in bad_leads(t):
        parts.extend(envelope(poly,end))
    points={x for a,b,m,k in parts for x in (a,b)}
    for i,(a,b,m,k) in enumerate(parts):
        for c,d,n,j in parts[:i]:
            if n!=m:
                cross=(k-j)/(n-m)
                if a<cross<b and c<cross<d:
                    points.add(cross)
    # Check exact values as well as one-sided limits at guard boundaries.
    attained=min((max(m*x+k for a,b,m,k in parts if a<=x<=b),x) for x in points)
    w,x=attained
    for u in points:
        for way in (-1,1):
            if u==0 and way==-1 or u==end and way==1:
                continue
            limit=max(m*u+k for a,b,m,k in parts if (a<u<=b if way<0 else a<=u<b))
            if limit<w:
                raise ArithmeticError("Unattained infimum requires separate check")
    f=fallback(t,w,x)
    return w,x,f


def fallback(t,w,x):
    """Largest f<=x avoiding all upper rays. Verify every projected failure."""
    top=x
    cuts=list(failures(t))
    for which,poly in cuts:
        if which==2:
            limits=[]
            for (c,m,l,p),e in poly:
                v=c+m*w+l*x
                if p:
                    if p<0 or not e:
                        raise ValueError("Unexpected upper ray")
                    limits.append(-v/p)
                elif v<0 or (e and v==0):
                    break
            else:
                top=min(top,max(limits))
    def triggered(row):
        (c,m,l,p),e=row
        z=c+m*w+l*x+p*top
        return z>0 if e else z>=0
    if any(all(map(triggered,poly)) for _,poly in cuts):
        raise ArithmeticError("Reconstructed policy loses")
    return top


def check_actions(t, width, x, f, fixed=False):
    """Check the proposed parent policy, including equality at report time.

    Before f, choose the smaller of f and the second action ceiling.
    At or after f, or for a fixed schedule, use f on all reports.
    """
    if width >= t.high-t.low:
        return
    if x is None or f is None or not f<=x<=t.target*t.slope or width<2*t.spread:
        raise ArithmeticError("Invalid policy inputs")
    one,q,p=basis(3)
    A,B=t.rates
    m=t.spread
    d=width-2*m
    for early in (True,False):
        delta=one*x-p
        floors=[one*(t.low+m),q if early else q+delta]
        ceilings=[one*(t.high-m),q+delta if early else q]
        valid=[(y,False) for y in (q,one*t.cap-q,p-q*B,q*A-p,delta if early else delta*(-1))]
        valid.extend((h-l-one*d,True) for h in ceilings for l in floors)
        at_fallback=[(one*(f+t.slope*t.lag)-delta,False)] if not fixed else []
        for violation in (
            [(h*A-l*B-one*(2*d),True) for h in ceilings for l in floors],
            [(h*A-one*(d+f),True) for h in ceilings],
            at_fallback+[(one*(f-d)-l*B,True) for l in floors]):
            if eliminate(valid+violation,0) is not None:
                raise ArithmeticError(f"Unresolvable report for {t}, width {width}, x={x}, f={f}")
