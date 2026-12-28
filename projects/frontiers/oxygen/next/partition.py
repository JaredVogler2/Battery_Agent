"""Energy attribution by interval rearrangement, conditional on nonnegative charge shares."""
import csv
from voltage import evaluate
from fractions import Fraction as Q
from functools import lru_cache
from io import StringIO
import sys

from voltage import HERE, Discharge
from constraints import extreme
from balance import SHARE


@lru_cache(None)
def curve(cycle):
    return Discharge(cycle)


def area(trace,nodes,widths,high):
    left = Q(0)
    lo,hi = Q(0),Q(0)
    for j,w in enumerate(widths):
        m = nodes[j+1]-nodes[j]
        if not 0<=m<=w:
            raise ArithmeticError("outside charge budget")
        x = left if high else left+w-m
        a,b = trace.window(x,x+m)
        lo += a
        hi += b
        left += w
    if left!=1:
        raise ArithmeticError("incomplete discharge")
    return lo,hi


@lru_cache(None)
def side(cycle,f,k,plotted,high):
    trace = curve(cycle)
    if k:
        nodes,widths,intensity = extreme(cycle,f,k,plotted,high)
    else:
        nodes,widths,intensity = (Q(0),f),(Q(1),),()
    lo,hi = area(trace,nodes,widths,high)
    # Always round outwards when evaluating the maximum or minimum.
    E = hi if high else lo
    R = E/f
    S = (trace.mean-E)/(1-f)
    if hi-lo>Q("1e-10"):
        raise ArithmeticError("area accuracy")
    return R,S,R-S,nodes,intensity


def result(f,g,k,plotted):
    if not 1>f>g>0:
        raise ValueError("early oxygen fraction must be larger")
    early = [side(2,f,k,plotted,h) for h in (False,True)]
    late = [side(100,g,k,plotted,h) for h in (False,True)]
    delta = curve(2).mean-curve(100).mean
    a,b = early[0][2],early[1][2]
    c,d = late[0][2],late[1][2]
    if not max(a,c)<0<min(b,d)-Q("1e-8"):
        raise ArithmeticError("contrast intervals do not overlap")
    bound = delta-(f-g)*min(b,d)
    return dict(early_f=f,late_f=g,mean2_V=curve(2).mean,mean100_V=curve(100).mean,
                fade_V=delta,needed_gap_V=delta/(f-g),gap2_min=a,gap2_max=b,
                gap100_min=c,gap100_max=d,oxygen_drop_min=early[0][0]-late[1][0],
                oxygen_drop_max=early[1][0]-late[0][0],
                remainder_drop_min=early[1][1]-late[0][1],
                remainder_drop_max=early[0][1]-late[1][1],
                larger_drop_min_V=bound,
                ordered_oxygen_min=delta-(1-g)*d,
                ordered_remainder_min=delta-f*b,
                symmetric_mix_max_V=(f-g)*(b+d)/2)


def robustness(lo2,hi2,lo100,hi100):
    if not 0<lo100<=hi100<lo2<=hi2<1:
        raise ValueError("invalid share boxes")
    caps = []
    for cycle,low,high in ((2,lo2,hi2),(100,lo100,hi100)):
        trace = curve(cycle)
        # The largest mean in any group of mass >= low occurs on [0,low].
        # The smallest mean for its complement occurs on [high,1].
        caps.append(trace.prefix(low)[1]/low-trace.window(high,1)[0]/(1-high))
    return curve(2).mean-curve(100).mean-(hi2-lo100)*min(caps)


def signed_bound(cycle):
    """Necessary opposite-sign throughput when both conditional means are fixed."""
    trace = curve(cycle)
    mid = Q("3.40")
    radius = Q("1.41")
    peak = trace.segments[0][1][0]
    trough = sum(trace.segments[-1][1])
    if not mid-radius <= trough < mid < peak <= mid+radius:
        raise ArithmeticError("unexpected path range")
    # Upper bound the positive part of V-mid. Integrate up to the last
    # lower bracket, then charge the whole gap at maximum voltage.
    for i,(x,y,P) in enumerate(trace.segments):
        if sum(y)<=mid:
            break
    lo,hi = Q(0),Q(1)
    for _ in range(45):
        t = (lo+hi)/2
        if evaluate(y,t) >= mid:
            lo = t
        else:
            hi = t
    cut = evaluate(x,lo)
    positive = (trace.integral[i]+evaluate(P,lo)-mid*cut
                +radius*(evaluate(x,hi)-cut))
    needed = (curve(2).mean-curve(100).mean)/(SHARE[2]-SHARE[100])
    f = SHARE[cycle]
    oxygen = trace.mean+(1-f)*needed
    missing = f*(oxygen-mid)-positive
    return dict(cycle=cycle,reference_V=mid,radius_V=radius,crossing_share=cut,
                area_upper_V=positive,fixed_oxygen_V=oxygen,
                fixed_remainder_V=oxygen-needed,opposition_lower=missing/radius)


def rows():
    for label,k,plotted in [("shares_only",0,False),("nominal",1,False),
                            ("marker_widths",1,True),("double_bars",2,False),
                            ("both",2,True)]:
        for i in (-1,0,1):
            for j in (-1,0,1):
                f,g = SHARE[2]+Q(i,200),SHARE[100]+Q(j,200)
                yield "attribution",dict(scenario=label,**result(f,g,k,plotted))
        if k:
            for cycle,f in SHARE.items():
                for high in (False,True):
                    R,S,gap,nodes,intensities=side(cycle,f,k,plotted,high)
                    yield "extremes",dict(scenario=label,cycle=cycle,early_fill=int(high),
                        oxygen_mean_V=R,other_mean_V=S,contrast_V=gap,
                        **{f"cumulative_{i}":v for i,v in enumerate(nodes)},
                        **{f"signal_{i}":v for i,v in enumerate(intensities)})
    for cycle in SHARE:
        yield "opposition",signed_bound(cycle)
    for r in ("0",".005",".02",".05",".08"):
        radius=Q(r)
        minimum=robustness(SHARE[2]-radius,SHARE[2]+radius,SHARE[100]-radius,SHARE[100]+radius)
        for e in map(Q,("0",".01",".025",".05",".10")):
            yield "stress",dict(share_radius=radius,voltage_error_V=e,
                                larger_drop_floor_V=minimum-2*e)


def tables():
    output = {}
    for table,record in rows():
        if table not in output:
            stream = StringIO()
            writer = csv.DictWriter(stream,list(record),lineterminator="\n")
            writer.writeheader()
            output[table] = stream,writer
        output[table][1].writerow({k:f"{float(v):.9f}" if isinstance(v,Q) else v
                                  for k,v in record.items()})
    return {name:stream.getvalue() for name,(stream,_) in output.items()}


def verify(write=False):
    for name,text in tables().items():
        path = HERE/(name+".csv")
        if write:
            path.write_text(text)
        if text != path.read_text():
            raise ValueError("stale table "+name)
        print("Checked",len(text.splitlines())-1,name,"rows")


if __name__=="__main__":
    verify("--write" in sys.argv)
