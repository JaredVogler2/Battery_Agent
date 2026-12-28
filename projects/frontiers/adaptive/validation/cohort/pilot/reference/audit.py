"""Maximin overlap on a discrete interval graph, no imports from the pilot solver.

A lead is indexed by command age in seconds. Adjacent matches are ordered
from the highest candidate v to the lowest, i.e. increasing age.
"""
from argparse import ArgumentParser
from fractions import Fraction as F
from math import ceil,floor,lcm

from files import read,save

A=F(5000,6732)
B=F(5000,6868)
j=F(60,7200)
D=F(20,1000)
d=F(36,1000)
LO=F(3809773,8500000)
HI=F("0.968788")-d
X0=d-j-(1-B)*D
Y0=j-(1-A)*(d-D)
T=19800
K=F(T,7200)


def edges(tick):
    """Full-result v intervals touching [LO,HI] in order of increasing age."""
    first=max(ceil(F(60,tick)),ceil((K-X0-B*HI)*7200/tick))
    last=ceil((K-X0-B*LO)*7200/tick)
    left=[]
    right=[]
    for i in range(first,last+1):
        x=F(T-i*tick,7200)
        left.append((x-X0)/B)
        right.append((x-Y0)/A)
    return left,right


def advance(prev,left,right):
    """At most one extra test. All amounts are integer units of a common scale."""
    out=[]
    k=0
    for i,r in enumerate(right):
        # prev is nonincreasing; r-left[k] is increasing in k.
        # The last k with r-left[k]<=prev[k] cannot move left as i grows.
        while k<i and r-left[k+1]<=prev[k+1]:
            k+=1
        a=max(prev[i],min(prev[k],r-left[k]))
        if k<i:
            a=max(a,min(prev[k+1],r-left[k+1]))
        out.append(a)
    return out


def overlaps(tick):
    """Yield max common shrink for each budget until full-grid saturation."""
    l,r=edges(tick)
    denominator=lcm(*(x.denominator for x in l+r+[HI]))
    left=[int(x*denominator) for x in l]
    right=[int(x*denominator) for x in r]
    initial=[v-int(HI*denominator) for v in right]
    full=min(initial[0],*(r-l for r,l in zip(right[1:],left)))
    previous=initial
    for n in range(1,len(left)+1):
        if previous[-1]>full:
            raise ValueError("Exceeds the adjacent-interval limit")
        yield F(previous[-1],denominator)
        if previous[-1]==full:
            return
        previous=advance(previous,left,right)
    raise ValueError("No saturation")


def deadline(width):
    """Convert a shrink in v to decision seconds relative to 330 min."""
    t=(1-A)*(d-D)-A*width
    return 60+7200*(t/(1-A) if t>=0 else t)


def results():
    for tick in (1,10,30,60):
        values=list(overlaps(tick))
        for row in read("../horizons"):
            if int(row["tick_s"])!=tick:
                continue
            n=row["budget"]
            budget=len(values) if n=="any" else int(n)
            w=values[min(len(values),budget)-1]
            ok=w>=0
            val=deadline(w) if ok else None
            if ok!=(row["used"]!="impossible"):
                raise ValueError("Different feasibility")
            if ok:
                if val!=F(int(row["seconds_num"]),int(row["seconds_den"])):
                    raise ValueError("Different horizon")
                if n=="any" and int(row["used"])!=budget:
                    raise ValueError("Different first saturation")
            yield dict(tick_s=tick,budget=n,overlap_mAh=float(w*1000),
                       deadline_extra_s=str(val) if ok else "impossible",
                       first_saturation=len(values))


def reference_commands(low,high,u=32,phase=0,drift=60,stamp=30,
                       slow=F("673.2"),fast=F("686.8")):
    """Two opposed binary hold-out predictions using independent end stamps.

    Inputs in mAh, mA and seconds. No upper recovery slope needed in the
    calculation. The tested physical model must imply slope < actual rate.
    For the optional offset phase, move the required stamp thresholds outward.
    """
    low,high=F(low),F(high)
    if not (u<low<=high<=3400-u and phase>=0 and min(drift,stamp)>=0 and 500<slow<=fast):
        raise ValueError("Out-of-range hold-out assumptions")
    survive=floor(T+phase+stamp+drift-3600*(low-u)/fast)+1
    done=ceil(T-phase-stamp-drift-3600*(high+u)/slow)-1
    if not drift<=done<survive<T-drift:
        raise ValueError("No such pair at this age")
    return done,survive


def external():
    for name,low,high in (("illustrative",F("684.066"),F("708.935")),
                          ("width100",650,750)):
        for phase in (0,60):
            stop,start=reference_commands(low,high,phase=phase)
            # Largest compatible threshold for the done requirement.
            boundary_hi=F("673.2")*(T-phase-30-stop-60)/3600-32
            boundary_lo=F("686.8")*(T+phase+30-start+60)/3600+32
            if not boundary_lo<low or not boundary_hi>high:
                raise ValueError("Non-strict threshold")
            # If both signs pass, the model only yields this wider band
            # from the signs alone. Use earliest possible survival-stop
            # time and latest possible finished-stop time respectively.
            sign_low=F("673.2")*(T+phase-30-start-60)/3600-32-F(500,3600)*max(0,phase-30)
            sign_high=F("686.8")*(T-phase+30-stop+60)/3600+32+F(500,3600)*max(0,phase-30)
            yield dict(example=name,low_mAh=float(low),high_mAh=float(high),
                       stamp_margin_s=phase,earlier_command_s=stop,later_command_s=start,
                       lower_test_mAh=float(boundary_lo),upper_test_mAh=float(boundary_hi),
                       pass_lower=float(sign_low),pass_upper=float(sign_high))


def run(write=False):
    save("graph",results(),write)
    save("holdout",external(),write)


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true")
    run(p.parse_args().write)
