"""Matched source duty and measured-support comparisons. No hardware control."""
from argparse import ArgumentParser
from collections import defaultdict
from pathlib import Path
import sys
from controls import HERE, pmp, split, split_limit, RATING
from evidence import save

sys.path.insert(0,str(HERE.parent/"bench"))
import bench
import source
from voltage_profile import segments, GAUSS3

EXTRA = .50                  # V above earlier 48.56 V guard
LEAD = .40                   # V above each insertion threshold
PRELOAD = 1.20               # A per ready module, lowest measured load
START_TIME = .25             # s debited per module, model only
TRANSFER = .003              # s per change


def gates(i, extra=EXTRA):
    first = bench.first_count(i)
    return [bench.GATES[0]+extra]*first + [g+extra for g in bench.GATES[first:]]


def intervals(profile, i, extra, lead):
    limits = gates(i,extra)
    warm = [v+lead for v in limits]
    cuts = [36,42,48, *limits,*warm, *(2*x for x,_ in RATING)]
    active = ready = 0
    for dq,a,b in segments(profile,cuts):
        v = (a+b)/2
        active=max(active,sum(v < x for x in limits))
        ready=max(ready,sum(v < x for x in warm))
        yield dq,a,b,active,ready-active


def module_loss(v,i,n,idle):
    # Hold the battery current fixed even while standby outputs dissipate 6 W.
    aux = idle*PRELOAD*5/bench.line_curve(v)[0] if idle else 0.
    j = bench.solve(v,i-aux/v,n)
    if j is None:
        raise ValueError("unmapped module load")
    return v*i-(v+n*5)*j


def duty(profile,i,extra=EXTRA,lead=LEAD):
    s = defaultdict(float)
    n_pre = [0.]*4
    seen = set()
    for dq,a,b,n,r in intervals(profile,i,extra,lead):
        if n:
            seen.add(n)
        s["hours"]+=dq/i
        s["active_h"]+=(dq/i if n else 0.)
        s["module_h"]+=r*dq/i
        s["all_h"]+=(4-n)*dq/i
        for k in range(n,n+r):
            n_pre[k]+=dq/i*3600
        for x,weight in GAUSS3:
            dt = weight*dq/i
            v = (a+b+x*(b-a))/2
            p = v*i
            if n or r:
                base = module_loss(v,i,n,0)
                warm = module_loss(v,i,n,r)
                s["base_loss_Wh"]+=dt*base
                s["warm_loss_Wh"]+=dt*warm
            s["all_ready_loss_Wh"]+=dt*module_loss(v,i,n,4-n)
            if v<48:
                s["tail_Wh"]+=dt*p
                s["warm_tail_loss_Wh"]+=dt*warm
                s["limit_Wh"]+=dt*min(p,split_limit(v))
                if v<42:
                    s["low_Wh"]+=dt*p
                if v<36:
                    s["missing_Wh"]+=dt*p
                if i==11.7:
                    for plot in ("efficiency","loss"):
                        for key,value in zip(("center","low","high"),split(v,i,plot)):
                            s[plot+"_"+key]+=dt*value
            if n and v>=42:
                for name,loss in zip(("center","low","high"),pmp(v,i)):
                    s["ti_"+name]+=dt*loss
                    if v<48:
                        s["pmp_tail_"+name]+=dt*loss
                if v<48:
                    s["stage_high"]+=dt*warm
                    s["stage_high_base"]+=dt*base
    s["min_lead_s"]=min(t/gates(i,extra).count(v)
                         for t,v in zip(n_pre,gates(i,extra)))
    # The startup debit can double-count part of the settled preload cost.
    # Treat elapsed startup seconds as a complete loss even on a live bus.
    s["event_Wh"]=70*i*(4*START_TIME+len(seen)*TRANSFER)/3600
    s["extra_Wh"]=(.5+.002*i*i)*s["hours"]+.8*s["active_h"]
    return s


def metrics(s):
    t,low,other = s["tail_Wh"],s["low_Wh"],s["extra_Wh"]+s["event_Wh"]
    l = s["warm_loss_Wh"]
    peer = lambda loss: .98*(loss-l)-other
    effective = l+other/.98
    return dict(tail_Wh=t, active_h=s["active_h"], soon_ready_module_h=s["module_h"],
                always_ready_module_h=s["all_h"], min_lead_s=s["min_lead_s"],
                stage_Wh=s["base_loss_Wh"], ready_surcharge_Wh=l-s["base_loss_Wh"],
                event_debit_Wh=s["event_Wh"], extra_Wh=s["extra_Wh"],
                tail_pct=100*(1-s["warm_tail_loss_Wh"]/t),
                parity_pct=100*(1-effective/t), vs95_Wh=peer(.05*t),vs98_Wh=peer(.02*t),
                always_vs95_Wh=.98*(.05*t-s["all_ready_loss_Wh"])-s["extra_Wh"],
                idle_budget_W=(.98*(.05*t-s["base_loss_Wh"])-s["extra_Wh"])/s["all_h"])


def comparator(s):
    t,low=s["tail_Wh"],s["low_Wh"]
    other=s["extra_Wh"]+s["event_Wh"]
    stage = s["warm_loss_Wh"]
    peer = lambda loss:.98*(loss-stage)-other
    pivot = lambda name:100*(1+peer(s[name])/(.98*low))
    ti95 = peer(s["ti_center"]+.05*low)
    output = dict(high_Wh=t-low, low_Wh=low, below36_Wh=s["missing_Wh"],
                  coverage_pct=100*(1-low/t),
                  TI_eff_pct=100*(1-s["pmp_tail_center"]/(t-low)),
                  stepped_eff_pct=100*(1-s["stage_high"]/(t-low)),
                  TI_guard_Wh=s["ti_center"]-s["pmp_tail_center"],
                  low_pivot_pct=pivot("ti_center"), no_guard_pivot_pct=pivot("pmp_tail_center"),
                  corner_min_pct=pivot("ti_low"),corner_max_pct=pivot("ti_high"),
                  vs_continued95_Wh=ti95, peer_extra_W=-ti95/s["active_h"],
                  TI_stock_pct=100*(1-(s["missing_Wh"]+s["pmp_tail_center"])/t),
                  TI_stock_fav_pct=100*(1-(s["missing_Wh"]+s["pmp_tail_low"])/t),
                  TDK_chart_cap_pct=100*s["limit_Wh"]/t)
    if "efficiency_center" in s:
        output.update(TDK_eff_pct=100*(1-s["efficiency_center"]/t),
                      TDK_lossplot_pct=100*(1-s["loss_center"]/t),
                      vs_TDK_Wh=peer(s["efficiency_center"]),
                      vs_TDK_low_Wh=min(peer(s[p+"_low"]) for p in ("efficiency","loss")),
                      vs_TDK_high_Wh=max(peer(s[p+"_high"]) for p in ("efficiency","loss")))
    return output


def budget_tests(s):
    """Declared stress tests. No empirical probability or confidence attached."""
    m,c=metrics(s),comparator(s)
    t=s["tail_Wh"]
    cost=.2*s["hours"]
    # ±0.5 percentage point of source tail energy per modeled route.
    one=.005*.98*t
    d=one+cost
    both=2*one+cost
    row=dict(absolute_Wh=cost, map_each_Wh=one,
             vs95_low=m["vs95_Wh"]-d,vs95_high=m["vs95_Wh"]+d,
             vs98_low=m["vs98_Wh"]-d,vs98_high=m["vs98_Wh"]+d,
             vs_TI95_low=c["vs_continued95_Wh"]-both,
             vs_TI95_high=c["vs_continued95_Wh"]+both)
    if "vs_TDK_Wh" in c:
        row.update(vs_TDK_low=c["vs_TDK_low_Wh"]-both,
                   vs_TDK_high=c["vs_TDK_high_Wh"]+both)
    return row


def observation_test(profile, amps):
    # With only logged points, the threshold may first be noticed too late.
    result=[]
    levels=gates(amps)
    for threshold in dict.fromkeys(levels):
        wake=next(q for q,v in profile if v<threshold+LEAD)
        qhit,vhit=next((q,v) for q,v in profile if v<threshold)
        old=sum(x>threshold for x in levels)
        count=levels.count(threshold)
        raw_lead=(qhit-wake)*3600/amps
        result.append(dict(trigger_V=threshold, old=old, added=count, sampled_lead_s=raw_lead,
                           first_seen_V=vhit, late_V=threshold-vhit,
                           floor_if_stressed_V=vhit+old*(4.84-.138)-.24,
                           too_late=int(raw_lead<count*START_TIME or threshold-vhit>.24)))
    return result


def replay(cache,write):
    cases,comparison,stress,sampled=[],[],[],[]
    for study,n,arm,_,_,dis,_ in source.profiles(cache):
        if study!="Song40" or arm!="4320":
            continue
        profile=[(q,16*v) for q,v in dis]
        for i in (11.7,13.497):
            data=duty(profile,i)
            keys=dict(cycle=n,input_A=i)
            cases.append(dict(**keys,**metrics(data)))
            comparison.append(dict(**keys,**comparator(data)))
            stress.append(dict(**keys,**budget_tests(data)))
            sampled.extend(dict(**keys,**r) for r in observation_test(profile,i))
    save("readiness.csv",cases,write)
    save("comparison.csv",comparison,write)
    save("uncertainty.csv",stress,write)
    save("sampled.csv",sampled,write)


if __name__=="__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("cache",type=Path)
    parser.add_argument("--fetch",action="store_true")
    parser.add_argument("--write",action="store_true")
    args=parser.parse_args()
    source.sources(args.cache,args.fetch)
    replay(args.cache,args.write)
    print("Eight source cases verified.")
