"""Two actual nominal-output maps, add-only or remove and reinsert."""
import argparse
from collections import defaultdict
from functools import lru_cache
from pathlib import Path
import sys
from evidence import HERE, save
from models import settle, line
from replay import profiles, AMPS, existing, segments, GAUSS3, GATE, RESERVE

sys.path.insert(0, str(HERE.parent / "bench"))
import bench


def voltage(which,j):
    if which=="RSD":
        return 5.
    base, slope, amps = (5.,.2632,36.) if which=="DCM5" else (12.,.6316,26.67)
    if not .1*amps < j <= amps:
        raise ValueError("light load or overcurrent")
    return base+slope*(1-j/amps)


def schedule(v, first, exchange):
    """Active modules, plus charged but unloaded input watts."""
    ready5 = 4. if first=="DCM5" else 6./bench.line_curve(v)[0]
    if v >= GATE:
        return (), ready5 if v < GATE+.4 else 0.
    if v >= GATE-4.84:
        return (first,), 6. if v < GATE-4.84+.4 else 0.
    if exchange and v >= GATE-11.64:
        return ("DCM12",), ready5
    return (first,"DCM12"),0.


@lru_cache(40000)
def solve(v,i,active,idle,plot):
    x = v*i-idle
    if not active:
        return x/v,0.,idle
    curves = []
    for name in active:
        if name == "RSD":
            c = bench.line_curve(v)
            curves.append(lambda j: 100*bench.at_load(c,j))
        else:
            curves.append(line(name,plot,v))

    def source(j):
        p = j*v
        for name,curve in zip(active,curves):
            value = curve(j)
            y = voltage(name,j)*j
            p += y*100/value if name == "RSD" or plot == "eta_pct" else y+value
        return p
    j = settle(source,x,6.82,12. if 'RSD' in active else 13.)
    if 'RSD' in active and j*5.16>60*bench.rating(v):
        raise ValueError("RSD maximum burden")
    lift = sum(voltage(name,j) for name in active)
    return j,lift,v*i-(v+lift)*j


def duty(n,profile,i,first,exchange,plot):
    t,step,ti = existing(n,i)
    gates = [GATE,GATE-4.84]+([GATE-11.64] if exchange else [])
    cuts = [*gates,GATE+.4,GATE-4.84+.4,48.,36.]
    costs = defaultdict(float)
    jmin,jmax = 50.,0.
    lower,upper = 100.,0.
    stages = []
    for dq,a,b in segments(profile,cuts):
        v = (a+b)/2
        state = sum(v<g for g in gates)
        if not stages or stages[-1]!=state:
            stages.append(state)
        if state:
            costs["active_h"] += dq/i
        for x,wt in GAUSS3:
            v = (a+b+x*(b-a))/2
            dt = dq/i*wt
            active, idle = schedule(v,first,exchange)
            j,lift,loss = solve(v,i,active,idle,plot)
            if idle>0:
                costs["ready"+str(state)] += dt
                costs["ready"] += dt*idle
            if active:
                jmin,jmax = min(jmin,j),max(jmax,j)
                lower,upper = min(lower,v+lift),max(upper,v+lift)
            costs["settled"] += dt*(loss-idle)
            if v>=48:
                costs["guard"] += dt*(loss-idle)
    if stages!=list(range(len(gates)+1)):
        raise ValueError("latched state mismatch")
    h = profile[-1][0]/i
    extra = (.50+.002*i*i)*h+.8*costs["active_h"]
    # M06 on at .080 + .0402, M13 at .120 + .0402, RSD per preceding replay.
    event = 70*i*((.1202 if first=="DCM5" else .250)+.1602+.010*len(gates))/3600
    spent = RESERVE*(costs["settled"]+costs['ready'])+extra+event
    room = RESERVE*.02*t
    return dict(cycle=n,input_A=i,first=first,exchange=int(exchange),plot=plot,
        low_bus_V=lower,high_active_bus_V=upper,jmin_A=jmin,jmax_A=jmax,
        ready5_s=3600*costs["ready0"],ready12_s=3600*costs["ready1"],
        hold5_s=3600*costs["ready2"],settled_Wh=costs["settled"],
        guard_Wh=costs["guard"],idle_Wh=costs["ready"],events_Wh=event,extra_Wh=extra,
        vs95_Wh=RESERVE*.05*t-spent,vs98_Wh=room-spent,vs_stepped_Wh=step-spent,
        vs_TI95_Wh=ti-spent,free_vs98_Wh=room-RESERVE*costs["settled"])


def replay(cache,write=False):
    rows = []
    for n, profile in profiles(cache, False):
        for i in AMPS:
            for first in (("DCM5","RSD") if i==11.7 else ("DCM5",)):
                for switch in (False,True):
                    for plot in ("eta_pct","loss_W"):
                        rows.append(duty(n,profile,i,first,switch,plot))
    save("pairs.csv",rows,write)


if __name__=="__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache",type=Path)
    p.add_argument("--write",action="store_true")
    a=p.parse_args()
    replay(a.cache,a.write)
    print("Two-module replay checked.")
