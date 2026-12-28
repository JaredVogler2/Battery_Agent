"""F20. Batch limits using exact rational arithmetic. No equipment interface.

Use fixed_width for all experiments specified in advance. Use plan or
bracket for a preassigned tuple of batch sizes, returning the entire first
batch. After its reports, update all the anchors and replan with the tail.
"""
from dataclasses import dataclass
from fractions import Fraction as R
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/"variation"))
from planner import Game, Meter, compose, ev, suffix_min, tolerance, observe, Band, Trial


def validate(order):
    if any(type(x) is not int or x <= 0 for x in order):
        raise ValueError("A batch needs a positive integer size")


def fixed_width(g, a, b, n):
    """Sharp worst-case diameter with n starts chosen before any reports."""
    a,b = g.validate(a,b)
    if type(n) is not int or n < 0:
        raise ValueError("Expected a nonnegative specimen count")
    u = g.mismatch
    if not n or b-a <= 2*u:
        return b-a
    left, right = a+u, b-u
    A,B,H,D,j = g.scales

    # Greedy reach v -> r v + c*d - t. Compute iterates as linear forms.
    laws = [(B/A, (2-A)/A, (2*j+(2-A-B)*D)/A)]
    if H:
        laws.append((B, (1-B)/H, (1-B)*(2*j+(1-B)*D)/H))

    def iterate(arm, initial):
        slope, coef, cost = laws[arm]
        v0,v1 = initial
        return slope*v0-cost, slope*v1+coef

    def needed(v):
        v0,v1=v
        return (right-v0)/(1+v1)

    # Once arm 2 wins it keeps winning as v increases. Enumerate the
    # switching point by building the lower envelope backwards.
    slope, off, gain = R(1), R(0), R(0)
    first=[(left,R(0))]
    for _ in range(n):
        first.append(iterate(0,first[-1]))
    exact = max(D,needed(first[-1]))
    blind = exact
    if H:
        m,c,t = laws[1]
        for k in range(n-1,-1,-1):
            slope,off,gain = m*slope, m*off-t, m*gain+c
            v0,v1 = first[k]
            blind=max(blind,needed((off+slope*v0,gain+slope*v1)))
    else:
        blind=max(blind,2*j+(1-B)*D)

    price = blind if g.gate is None else min(blind,max(g.gate,exact))
    return min(b-a,2*u+price)


@dataclass(frozen=True)
class Result:
    width: R
    passes: bool
    starts: tuple = ()


def maps(g, reach):
    """Continuation reach G -> rightward coverage R and first action S."""
    high,inv = g.boundaries(reach)
    costs = suffix_min(high)
    return compose(inv,costs),costs


def prepend(g, reach, k):
    if len(reach)==1:
        return reach
    advance,_ = maps(g,reach)
    new=reach
    for _ in range(k):
        new=compose(new,advance)
    while len(new)>1 and new[-2][1]==new[-1][1]:
        new=new[:-1]
    return new


def plan(g,a,b,order,width):
    """Exact diameter decision. order=(3,2) means one feedback opportunity."""
    a,b = g.validate(a,b)
    validate(order)
    width=tolerance(width)
    if b-a<=width:
        return Result(width,True)
    if not order or width<g.limit(a,b):
        return Result(width,False)
    y,z=b-g.mismatch,a+g.mismatch
    d=width-2*g.mismatch
    reach=((R(0),d),(y-d,y))
    for k in reversed(order[1:]):
        reach=prepend(g,reach,k)
    top=reach[-1][0]
    if z>=top:
        return Result(width,True)  # can skip this entire batch
    step,choice=maps(g,reach)
    starts=[]
    for _ in range(order[0]):
        x=min(ev(choice,z),g.L*(g.target-g.meter.drift))
        starts.append(g.target-x/g.L)
        z=ev(step,z)
        if z>=top:
            return Result(width,True,tuple(sorted(starts)))
    return Result(width,False)


def bracket(g,a,b,order,steps=26):
    """[lower, implementable upper result] for a fixed batch allocation."""
    a,b=g.validate(a,b)
    lo=g.limit(a,b)
    p=plan(g,a,b,order,lo)
    if p.passes:
        return lo,p
    if len(order)==1:
        lo=fixed_width(g,a,b,order[0])
        p=plan(g,a,b,order,lo)
        if not p.passes:
            raise ArithmeticError("Parallel cover disagrees with closed optimum")
        return lo,p
    hi=Result(b-a,True)
    for _ in range(steps):
        step=plan(g,a,b,order,(lo+hi.width)/2)
        if step.passes:
            hi=step
        else:
            lo=step.width
    return lo,hi


def best_two(g,a,b,n,steps=26):
    """Best of all fixed splits into at most two batches. Tie break by smaller first."""
    if n<2:
        lo,hi=bracket(g,a,b,(n,),steps)
        return lo,hi,(n,)
    splits=[(k,n-k) for k in range(1,n)]
    costs=[(*bracket(g,a,b,o,steps),o) for o in splits]
    _,hi,p=min(costs,key=lambda t:t[1].width)
    return min(t[0] for t in costs),hi,p
