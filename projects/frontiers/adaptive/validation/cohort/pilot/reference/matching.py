"""Finite cross-cell obstructions under bounded voltage readout error.

All mAh values concern a continuation of the measured pulse train. All
cross-cell comparisons are made at one temperature. No raw files needed.
"""
from argparse import ArgumentParser
from dataclasses import dataclass

from files import read,save,HERE,digest

PLAN="2fad61721872539a7a8e6e711fd655a6b229da1e0d2254e7a4e314fafbd94a44"
METHODS=("last","rest","loaded","curve","curve_load")
TEMPS=(10,20,30,50)
CUTS=(.5,1,2,5,10)
THRESHOLDS=(64,100,64*29/34,100*29/34)


@dataclass(frozen=True)
class Pair:
    i:int
    k:int
    q:float
    qmin:float
    qmax:float
    eta:dict


def separation(a,b):
    """Nominal difference and sharp min/max absolute differences of intervals."""
    x,l,h=(float(a[name]) for name in ("mAh","lo","hi"))
    y,r,s=(float(b[name]) for name in ("mAh","lo","hi"))
    return abs(x-y),max(0.,l-s,r-h),max(h-r,s-l)


def all_pairs():
    windows={(int(r["temp"]),int(r["cell"]),int(r["index"])):r for r in read("windows")}
    grouped={t:[] for t in TEMPS}
    for r in read("radii"):
        t,i,k=(int(r[x]) for x in ("temp","i","k"))
        x,y=windows[t,1,i],windows[t,2,k]
        vals={m:int(r[m])/1e6 for m in METHODS}
        grouped[t].append(Pair(i,k,*separation(x,y),vals))
    return grouped


def strongest(eligible,method,cut):
    matches=[r for r in eligible if r.eta[method]<=cut]
    nominal=max(matches,key=lambda z:z.q,default=None)
    robust=max(matches,key=lambda z:z.qmin,default=None)
    return dict(n=len(matches),i=nominal.i if nominal else None,
                k=nominal.k if nominal else None,
                eta_mV=nominal.eta[method] if nominal else None,
                gap=nominal.q if nominal else None,
                lo=nominal.qmin if nominal else None,
                hi=nominal.qmax if nominal else None,
                best_lo=robust.qmin if robust else None,
                n_over64=sum(r.q>64 for r in matches),
                n_over100=sum(r.q>100 for r in matches))


def threshold(rows,method,b):
    return min((r.eta[method] for r in rows if r.q>b),default=None)


def batch():
    cases=[]
    limits=[]
    for t,rows in all_pairs().items():
        # Fixed count and unknown count are primary. ±1 difference and
        # ±2 difference stress a missed index or one error on each side.
        for distance in ("free",0,1,2):
            sub=[r for r in rows if distance=="free" or abs(r.i-r.k)<=distance]
            for name in METHODS:
                key=dict(temp=t,max_index_gap=distance,observer=name,pairs=len(sub))
                for e in (CUTS if distance in ("free",0) else (2,)):
                    cases.append(dict(**key,tol_mV=e,**strongest(sub,name,e)))
                if distance in ("free",0):
                    for b in THRESHOLDS:
                        limits.append(dict(**key,threshold_mAh=b,
                                           critical_mV=threshold(sub,name,b)))
    return cases,limits


def totals():
    stages=read("totals")
    for t in TEMPS:
        a,b=sorted((r for r in stages if int(r["temp"])==t),key=lambda x:x["cell"])
        nominal,lo,hi=separation(a,b)
        def error(row):
            return abs(float(row["table_mAh"])-float(row["mAh"]))
        def flat(row):
            return abs(float(row["table_mAh"])-float(row["one_s"]))
        yield dict(temp=t,gap=nominal,lo=lo,hi=hi,table_gap=abs(int(a["table_mAh"])-int(b["table_mAh"])),
                   timestamp_error1=error(a),timestamp_error2=error(b),
                   one_s_error1=flat(a),one_s_error2=flat(b))


def run(write=False):
    if digest(HERE/"PLAN.md")!=PLAN:
        raise ValueError("Check access plan")
    cases,limits=batch()
    save("cases",cases,write)
    save("limits",limits,write)
    save("capacity_check",totals(),write)


if __name__=="__main__":
    cli=ArgumentParser(description=__doc__)
    cli.add_argument("--write",action="store_true")
    run(cli.parse_args().write)
