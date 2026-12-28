"""Reproduce every batch and timing comparison in this directory."""
from fractions import Fraction as R
from io import StringIO
import csv
import argparse
from batches import Game, Meter, HERE, plan, bracket, fixed_width, best_two
from solve import readings, TARGET
from crossings import Population
import lithium


def scenarios():
    for name,u in (("wide",1),("lan",1),("zhang",R(32,1000))):
        if name=="zhang":
            m=Meter(".6732",".6868",R(1,60),".010")
            L,Q,T = lithium.L,lithium.Q,R("5.5")
            v=lithium.prior(lithium.data(R(".005"),R(".110")),u).limits(T)
            a,b=v.low,v.high
            scale,margin=1000,R(1,1000)
        else:
            m=Meter(147,153,R(1,60),R(1,4))
            L,Q,T=65,100,TARGET
            if name=="wide":
                a,b=R(0),R(Q)
            else:
                v=Population(readings(100,1),[u]*6,L).limits(T)
                a,b=v.low,v.high
            scale,margin=1,R(1,10)
        for s in (None,60,30,0):
            g=Game(L,Q,T,m,None if s is None else R(s,3600),u)
            yield name,s,g,a,b,scale,margin


def needed(g,a,b,goal):
    def few(mode):
        for n in range(1,257):
            if mode=="parallel":
                ok=fixed_width(g,a,b,n)<=goal
            elif mode=="sequential":
                ok=g.decide(a,b,n,goal).passes
            else:
                if n==1:
                    ok=g.decide(a,b,1,goal).passes
                else:
                    ok=any(plan(g,a,b,(k,n-k),goal).passes for k in range(1,n))
            if ok:
                return n
        raise ArithmeticError("Extend count search")
    return [few(x) for x in ("parallel","two","sequential")]


def tolerable(g,a,b):
    """Peak absolute hidden rate half-range, bisection in mA for the 100 mAh test."""
    def splits(error_ma):
        r=R(".68")
        m=Meter(r-error_ma/1000,r+error_ma/1000,R(1,60),R(".01"))
        trial=Game(g.L,g.cap,g.target,m,g.eta,g.mismatch)
        return [k for k in range(1,6) if plan(trial,a,b,(k,6-k),".100").passes]
    lo,hi=R(0),R("6.8")
    if not splits(lo) or splits(hi):
        raise ArithmeticError("Changed rate boundary")
    for _ in range(30):
        mid=(lo+hi)/2
        if splits(mid):
            lo=mid
        else:
            hi=mid
    return lo,hi,splits(lo)


def fmt(v):
    return f"{float(v):.8f}"


def tables():
    output={}
    def add(name,header):
        out=StringIO()
        writer=csv.writer(out,lineterminator="\n")
        writer.writerow(header.split())
        output[name+".csv"]=out
        return writer.writerow
    cost=add("widths","case units end_error_s n floor parallel two_lo two_hi "
             "split sequential_lo sequential_hi")
    counts=add("counts","case units end_error_s floor goal fixed_n two_round_n sequential_n")
    settings=add("starts","case end_error_s n scheme batch_size_1 batch_size_2 "
                 "index start_min start_exact_h")
    timing=add("rounding","total_start_error_s two6_lower_mAh two6_upper_mAh first_n "
               "any_split_pass100 first_nominal_whole_s_at100")
    cutoff=add("calibration","end_error_s rate_half_pass_mA rate_half_fail_mA winning_first_n")
    first=add("first_gain","case units n previous_fixed fixed_blind fixed_exact")
    control=add("control","meter end_error_s floor_mAh fixed6_mAh two6_upper_mAh "
                "sequential6_upper_mAh fixed_n100 two_n100 sequential_n100")
    for name,s,g,a,b,scale,margin in scenarios():
        key=[name,"mAh" if scale==1000 else "pp","none" if s is None else s]
        if s is None:
            exact=Game(g.L,g.cap,g.target,g.meter,0,g.mismatch)
            for n in range(1,257):
                blind=fixed_width(g,a,b,n)
                timed=fixed_width(exact,a,b,n)
                if timed<blind:
                    first(key[:2]+[n,fmt(prev*scale),fmt(blind*scale),fmt(timed*scale)])
                    break
                prev=blind
        if name=="zhang" and s is None:
            for delay in ("60","60.5","61"):
                alt=Game(g.L,g.cap,g.target,Meter(".679",".681",R(delay)/3600,".010"),None,g.mismatch)
                low,high,split=best_two(alt,a,b,6)
                policies=[plan(alt,a,b,(k,6-k),".100") for k in range(1,6)]
                ok=any(x.passes for x in policies)
                t=" ".join(str(round(x*3600)) for x in policies[2].starts) if delay=="60.5" else ""
                timing([delay,fmt(1000*low),fmt(1000*high.width),split[0],int(ok),t])
        if name=="zhang" and s in (None,30):
            h0,h1,options=tolerable(g,a,b)
            cutoff([key[-1],h0,h1,"|".join(map(str,options))])
            for dev in ("hidden","calibrated","one_mA"):
                meter=g.meter if dev=="hidden" else Meter.fixed(".68",R(1,60),".010")
                if dev=="one_mA":
                    meter=Meter(".679",".681",R(1,60),".010")
                alt=Game(g.L,g.cap,g.target,meter,g.eta,g.mismatch)
                price=[alt.limit(a,b),fixed_width(alt,a,b,6),
                       best_two(alt,a,b,6)[1].width,alt.budget(a,b,6,26)[1].width]
                control([dev,key[-1]]+[fmt(1000*x) for x in price]+needed(alt,a,b,R(".100")))
        floor=g.limit(a,b)
        counts(key+[fmt(scale*floor),fmt(scale*(floor+margin))]+needed(g,a,b,floor+margin))
        for n in range(1,7):
            d=fixed_width(g,a,b,n)
            fixed=plan(g,a,b,(n,),d)
            lo,hi,split=best_two(g,a,b,n)
            l,h=g.budget(a,b,n,26)
            if not (fixed.passes and d>=lo and hi.width>=l):
                raise ArithmeticError("Batch order or cover violation")
            cost(key+[n,fmt(scale*floor),fmt(scale*d),fmt(scale*lo),fmt(scale*hi.width),
                    "+".join(map(str,split)),fmt(scale*l),fmt(scale*h.width)])
            if n in (4,6) and s in (None,30):
                for label,p,k in (("fixed",fixed,n),("two",hi,split[0])):
                    for i,z in enumerate(p.starts,1):
                        settings([name,key[-1],n,label,k,n-k,i,fmt(60*z),z])
    return {k:v.getvalue() for k,v in output.items()}


def verify(write=False):
    for name,txt in tables().items():
        if write:
            (HERE/name).write_text(txt)
        elif (HERE/name).read_text()!=txt:
            raise ValueError(f"Changed {name}")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    verify(parser.parse_args().write)
    print("Checked batch controls")
