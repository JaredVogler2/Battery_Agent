"""Same battery, one independently energized output vs ordinary conversion."""
import argparse
from collections import defaultdict
from functools import lru_cache
from pathlib import Path
import sys
from evidence import HERE, save, read, verify
from models import series, regulator, pass48, startup, trim, SPECS
from bounds import GRID, analyze

sys.path.insert(0, str(HERE.parent/'extension'))
import source
from voltage_profile import segments, GAUSS3, terminal

AMPS = (11.7, 13.497)
GATE = 49.06
PREP = 49.46
RESERVE = .98
PLOTS = ("eta_pct", "loss_W")


def profiles(cache, fetch):
    """First four profiles only, pinned Song workbook only."""
    pmc, digest = source.FILES[source.SONG]
    url = f"{source.PMC}/{pmc}/{source.SONG}" if fetch else None
    verify(cache/source.SONG,digest,url)
    gen = source.profiles(cache)
    try:
        for expected in (5,50,150,400):
            study,n,mode,unit,_,dis,_ = next(gen)
            if (study,n,mode,unit) != ("Song40",expected,"4320","Wh"):
                raise ValueError("unexpected Song workbook order")
            yield n, [(q,16*v) for q,v in dis]
    finally:
        gen.close()


def bin_energy(profile, n=GRID):
    """Exact piecewise-linear terminal Wh per tail bin."""
    cuts = [48-16*j/n for j in range(n+1)]
    bins = [0.]*n
    for dq,a,b in segments(profile,cuts):
        v = .5*(a+b)
        if not 32 <= v <= 70:
            raise ValueError("out of 16S envelope")
        if v < 48:
            bins[min(n-1,int((48-v)*n/16))] += v*dq
    return bins


def existing(n,i):
    def row(name):
        rows = read("../transition/"+name+".csv")
        return next(r for r in rows if int(r["cycle"])==n and float(r["input_A"])==i)
    a, b = row("readiness"), row("comparison")
    # Infer effective penalties directly from the matched old net margins.
    t = float(a["tail_Wh"])
    step = RESERVE*.02*t-float(a["vs98_Wh"])
    ti = step+float(b["vs_continued95_Wh"])
    return t, step, ti


@lru_cache(80000)
def point(v,i,plot):
    return (regulator(v,i,plot), *([series(r,v,i,plot) for r in SPECS] if v<GATE else ()))


def run(n, profile, i, quad=GAUSS3):
    t, step, ti = existing(n,i)
    hours = profile[-1][0]/i
    draws = defaultdict(float)
    obs = defaultdict(list)
    active = ready = False
    for dq,a,b in segments(profile, [48,60,GATE,PREP,40.06,32.56]):
        mid = (a+b)/2
        ready |= mid < PREP
        active |= mid < GATE
        # A latched module cannot leave its line range, nor revert modes
        # for the pointwise expressions below. Check on the actual profiles.
        if (ready != (mid < PREP) or active != (mid < GATE) or
                (ready and max(a,b)>50)):
            raise ValueError("readiness rebound requires explicit state model")
        if ready and not active:
            draws['ready_h'] += dq/i
        if active:
            draws['active_h'] += dq/i
            slew = abs(trim('trim9',b)-trim('trim9',a))*i/(3600*dq)
            draws['trim_rate'] = max(slew,draws['trim_rate'])
        if mid < 48:
            draws['tail'] += dq*mid
            draws['tail_h'] += dq/i
        elif mid > 60:
            draws['above60_Wh'] += dq*mid
        for x, weight in quad:
            v = mid + x*(b-a)/2
            dt = dq/i*weight
            for plot in PLOTS:
                (j,loss), *series_points = point(v,i,plot)
                obs['reg',plot].append((j,loss))
                draws['full',plot] += loss*dt
                if v < 48:
                    draws['tail',plot] += loss*dt
                elif v > 60:
                    draws['buck',plot] += loss*dt
                if active:
                    for route,(j,lift,heat) in zip(SPECS,series_points):
                        obs[route,plot].append((j,lift,heat,j*lift,v+lift))
                        draws[route,plot] += heat*dt
                        if v < 48:
                            draws[route,plot,'tail'] += heat*dt
    if abs(t-draws['tail']) > 1e-6:
        raise ValueError("previous battery totals not reproduced")
    t = draws['tail']
    pack = terminal(profile)
    rows, refs = [], []
    for plot in PLOTS:
        j, heat = zip(*obs['reg',plot])
        bypass = RESERVE*draws['tail',plot]
        continuous = RESERVE*draws['full',plot]
        peer95, peer98 = RESERVE*.05*t, RESERVE*.02*t
        avg = pass48(i,plot)
        refs.append(dict(cycle=n,input_A=i,plot=plot,whole_h=hours,tail_h=draws['tail_h'],
            total_Wh=pack,tail_Wh=t,above60_Wh=draws["above60_Wh"],
            direct_delivered_Wh=RESERVE*(pack-t), ideal98_delivered_Wh=RESERVE*pack-peer98,
            jmin_A=min(j),jmax_A=max(j), peak_W=max(heat),
            regulator_loss_Wh=draws['full',plot],buck_zone48set_Wh=draws['buck',plot],
            regulator_vs_direct_Wh=RESERVE*t-continuous,
            bypass_tail_pct=100*(1-draws['tail',plot]/t),
            bypass_vs98_Wh=peer98-bypass, bypass_vs_stepped_Wh=step-bypass,
            bypass_vs_TI95_Wh=ti-bypass,pass48_W=avg,
            pass48_cost_projection_Wh=RESERVE*avg*(hours-draws['tail_h'])))
        for route,(_,_,rated,_,idle,soft,ripple) in SPECS.items():
            j,lift,heat,power,bus = zip(*obs[route,plot])
            base = draws[route,plot]
            ready_time = draws["ready_h"]
            # Assumed >10% preload after startup for the high no-load step.
            # No use of a chart outside measured support. 40 W is a budget,
            # not measured startup data. Unloaded case also reported.
            warm = (40. if route=="fixed18" else idle)*ready_time
            event = 70*i*(.040+.0002+soft+.010)/3600
            extra = (.50+.002*i*i)*hours+.8*draws['active_h']
            spent = RESERVE*(base+warm)+event+extra
            rows.append(dict(cycle=n,input_A=i,route=route,plot=plot,
                gate_lead_s=3600*ready_time,active_h=draws['active_h'],
                max_trim_slope_Vs=draws['trim_rate'] if route=='trim9' else 0.,
                jmin_A=min(j),jmax_A=max(j), min_bus_V=min(bus),max_bus_V=max(bus),
                peak_W=max(power), peak_heat_W=max(heat),
                tail_loss_Wh=draws[route,plot,'tail'],guard_loss_Wh=base-draws[route,plot,'tail'],
                no_load_ready_Wh=idle*ready_time,charged_ready_Wh=warm,
                events_Wh=event,extra_Wh=extra,
                delivered_Wh=RESERVE*pack-spent,
                break_even_pct=100*(1-spent/(RESERVE*t)),
                vs_direct_Wh=RESERVE*t-spent,vs95_Wh=peer95-spent,vs98_Wh=peer98-spent,
                vs99_Wh=RESERVE*.01*t-spent,vs_TI95_Wh=ti-spent,vs_stepped_Wh=step-spent,
                vs_i9C_reg_Wh=continuous-spent,vs_i9C_byp_Wh=bypass-spent,
                free_tail_only_vs98_Wh=peer98-RESERVE*draws[route,plot,'tail'],
                post_ready_budget98_W=(peer98-RESERVE*(base+warm)-event)/hours))
    return rows,refs


def replay(cache,write=False,fetch=False):
    series_grid,reg,bins = [],[],[]
    for n, profile in profiles(cache,fetch):
        for i in AMPS:
            a,b = run(n,profile,i)
            series_grid.extend(a)
            reg.extend(b)
        for idx,w in enumerate(bin_energy(profile)):
            bins.append(dict(cycle=n, bin=idx, energy_Wh=float(f"{w:.8f}")))
    save("bins.csv", bins, write)
    analyze(bins,write)
    save("routes.csv",series_grid,write)
    save("regulator.csv",reg,write)
    save("entry.csv",[startup(r,i) for i in AMPS for r in SPECS],write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache",type=Path)
    p.add_argument("--write",action="store_true")
    p.add_argument("--fetch",action="store_true")
    a=p.parse_args()
    replay(a.cache,a.write,a.fetch)
    print("Four Song profiles, comparator totals and bridge tables checked.")
