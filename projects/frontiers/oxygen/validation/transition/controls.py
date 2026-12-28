"""Manufacturer-curve comparators. Inputs in V and A. Returned losses in W."""
import csv
from bisect import bisect_left
from itertools import pairwise
from pathlib import Path

HERE = Path(__file__).resolve().parent


def rows(name):
    with (HERE/name).open() as f:
        return list(csv.DictReader(f))


def bracket(points, x):
    if x<points[0][0]-1e-8 or x>points[-1][0]+1e-8:
        raise ValueError("no extrapolation")
    k = min(len(points)-1,max(1,bisect_left(points,(x,))))
    return points[k-1],points[k]


def lerp(points, x):
    (a,p),(b,q) = bracket(points,x)
    return p+(q-p)*(x-a)/(b-a)


def ti_lines():
    curves = {}
    for row in rows("ti.csv"):
        line, i = int(row["nominal_V"]),float(row["A"])
        lost = float(row["Vin"])*i*(1-float(row["reported_pct"])/100)
        curves.setdefault(line, []).append((i,lost))
    return curves


TI = ti_lines()
TDK = {}
for row in rows("tdk.csv"):
    pin = float(row["Pin_W"])
    key = (row["plot"], int(row["line_V"]))
    TDK.setdefault(key,[]).append((pin,pin-float(row["Pout_W"])))
RATING = [(float(r["Vin"]),float(r["allowable_A"])) for r in rows("ratings.csv")]


def pmp(v,i):
    """Interpolated power loss and range of bracketing table cells."""
    a,b = (42,48) if v<=48 else (48,53)
    central = lerp([(j,lerp(TI[j],i)) for j in (a,b)],v)
    values = [loss for j in (a,b) for _,loss in bracket(TI[j],i)]
    return central,min(values),max(values)


def split(v,i,plot="efficiency"):
    """Two matched 8S sources, two separate 28 V loads. No common bus assumed.

    Interpolate endpoint losses at a common fraction of last plotted Pin.
    Then sweep all endpoint pairs in the retained range interpolating to v*i/2.
    For fixed v, feasible pairs form a line in (Pin10, Pin24). The loss on
    that line is piecewise affine with slope changes only at stored knots.
    """
    if not 32 <= v <= 48:
        raise ValueError("outside selected source span")
    a, b = TDK[plot,10], TDK[plot,24]
    x, p = v/2, v*i/2
    s = (x-10)/14
    if s==1:
        loss = 2*lerp(b,p)
        return loss,loss,loss
    scale = p/((1-s)*a[-1][0]+s*b[-1][0])

    def blend(pa,pb):
        return 2*((1-s)*lerp(a,pa)+s*lerp(b,pb))

    central = blend(scale*a[-1][0],scale*b[-1][0])
    values = [central]
    for pa,_ in a:
        pb = (p-(1-s)*pa)/s
        if b[0][0]<=pb<=b[-1][0]:
            values.append(blend(pa,pb))
    for pb,_ in b:
        pa = (p-s*pb)/(1-s)
        if a[0][0]<=pa<=a[-1][0]:
            values.append(blend(pa,pb))
    return central, min(values), max(values)


def split_limit(v, output=28.):
    return 2*min(300.,output*lerp(RATING,v/2))


def min_margin(i, eta, vo):
    # Piecewise linear current difference. Its minimum occurs at a knot.
    xs=[16.,24.] + [x for x,_ in RATING if 16<x<24]
    return min(lerp(RATING,x)-x*i*eta/vo for x in xs)
