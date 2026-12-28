"""Direct physical feasibility by exact projection, separate from the reach algorithm."""
from fractions import Fraction as R
from itertools import product
from functools import lru_cache
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"check"))
from enumerate_lp import Row, basis, eliminate


@lru_cache(maxsize=32)
def pairs(game):
    """Raw measurement constraints. Project onto h, low parent v, high parent y."""
    g=game
    m=g.meter
    one,h,v,y,t1,t2,q1,q2,f1,f2=basis(10)
    # f_i = own-world parent at the true stop. q_i = fresh specimen there.
    rows=[h-one*m.drift,v,y-v,one*g.cap-y]
    for end,q,f in [(t1,q1,f1),(t2,q2,f2)]:
        rows.extend((f,q,one*g.cap-f,one*g.cap-q,
                     end-h+one*m.drift-q*(1/m.fast),
                     h+one*m.drift+q*(1/m.slow)-end,
                     one*g.mismatch+f-q, one*g.mismatch+q-f))
    for a,b in [(q1,q2),(q2,q1)]:
        rows.append(one*(2*m.error)+a-b)
    if g.eta is not None:
        rows.extend((one*(2*g.eta)+t1-t2,one*(2*g.eta)+t2-t1))
    answer=[]
    for s1,s2 in product((-1,1),repeat=2):
        work=rows.copy()
        for t,f,level,sign in [(t1,f1,v,s1),(t2,f2,y,s2)]:
            dt=(t-one*g.target)*sign
            df=(f-level)*sign
            work.extend((dt,df,dt*g.L-df))
        polygon=eliminate([(r,False) for r in work],3)
        if polygon is not None:
            answer.append(tuple(polygon))
    return tuple(answer)


def can_share(g,h,v,y):
    return any(all(b+c*h+d*v+f*y>=0 for (b,c,d,f),_ in poly) for poly in pairs(g))


def bad_starts(g,a,b,d,reach=None):
    """Nominal starts allowing a strictly losing child in a domain box.

    reach lists (core lower, core upper) knots for the remaining trials.
    Without it, the child must simply exceed width d.
    """
    one,h,v,y=basis(4)
    if reach is None:
        intervals=[[(y-v-one*d,True)]]
    else:
        intervals=[]
        for (u,p),(w,q) in zip(reach,reach[1:]):
            left=v+one*g.mismatch
            above=y-one*(g.mismatch+p)-(left-one*u)*((q-p)/(w-u))
            intervals.append([(left-one*u,False),(one*w-left,False),(above,True)])
    result=[]
    for poly,region in product(pairs(g),intervals):
        constraints=[(v-one*a,False),(one*b-y,False)] + list(poly)+region
        limits=eliminate(constraints,1)
        if limits is None:
            continue
        lower=max((-c,s) for (c,t),s in limits if t==1)
        upper=min(((c,not s) for (c,t),s in limits if t==-1),default=(None,False))
        if upper[0] is None or lower[0]<upper[0] or (lower[0]==upper[0] and not lower[1] and upper[1]):
            result.append((lower[0],not lower[1],*upper))
    return result


def excluded(h,parts):
    return any((lo<h or (left and lo==h)) and
               (hi is None or h<hi or (right and h==hi))
               for lo,left,hi,right in parts)


def all_blocked(g,parts):
    """Do bad intervals cover every possible nominal start? Endpoints count."""
    points=sorted({g.meter.drift} | {x for l,_,r,_ in parts for x in (l,r) if x is not None})
    probe=points + [(l+r)/2 for l,r in zip(points,points[1:])] + [points[-1]+1]
    return all(excluded(x,parts) for x in probe if x>=g.meter.drift)
