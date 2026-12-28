"""Offline second-half comparison and bounded-meter sensitivity."""
from argparse import ArgumentParser
from statistics import mean
from study import (read,write,digest,HERE,label,MODES,statistics)
from score import key,stats,run as original_scores

PLAN2="0d9aa738541896f4d48051e3e4a74ffe7f27a8ab0528b53a4fe9b4f8e2d8dd32"
ROOT=HERE/"reserve"
BLOCKS2=(203,219,241,259,275,295,319,345,369,378,405)
GRIDS=(0,32)
BASE=("third","peers","balance")
PLUS=("straight",)+tuple(a+b for a in BASE for b in ("_at","_fill"))
ARMS=("observed",)+BASE+PLUS


def all_modes():
    return ("C","W","C_to_W","C_full","W_full")


def measurements(legs,predictions,meters):
    """One value per paired reading. All marker durations/charges are shared."""
    ready={}
    for r in legs:
        ix=(*key(r),int(r["grid"]),int(r["leg"]))
        if ix in ready:
            raise ValueError("Repeated row")
        ready[ix]=r
    if len(ready)%2:
        raise ValueError("Missing leg")
    result=[]
    for ix in ready:
        if ix[-1]==2:
            continue
        a,b=ready[ix],ready[(*ix[:-1],2)]
        block,mode,p,grid,_=ix
        h1,h2=float(a["h"]),float(b["h"])
        j1,j2=float(a["j"]),float(b["j"])
        m1,m2=h1*float(a["ma"]),h2*float(b["ma"])
        row=dict(block=block,mode=mode,branch=p,grid=grid,
                 independent=h1/j1+h2/j2,shared=abs(h1/j1-h2/j2),zero=0.,
                 clock=None,two_voltage=None)
        for name in ARMS:
            row[name]=label(float(a[name]),float(b[name]),m1,m2,j1,j2)
        if mode in MODES:
            ref=predictions[key(a)]
            q=meters[key(a)]
            for method in ("clock","two_voltage"):
                row[method]=float(ref[method])
            for i,r in enumerate((a,b),1):
                if any(abs(float(r[k])-float(ref[k+str(i)]))>1e-7 for k in ("h","j")):
                    raise ValueError("Voltage interval changed")
                if abs(float(r["observed"])-float(q[f"p{p}_{i}"]))>1e-6:
                    raise ValueError("Target meter drift")
                others=sum(float(q[f"p{k}_{i}"]) for k in (1,2,3) if k!=p)
                if abs(float(r["balance"])+others-float(q[f"total_{i}"]))>1e-6:
                    raise ValueError("Failed sum check")
        result.append(row)
    if len(result)*2!=len(ready):
        raise ValueError("Bad measurement table")
    eligible={key(r) for r in predictions.values() if r["valid"]=="1" and r["mode"]!="W_raw"}
    for grid in GRIDS:
        if eligible!={key(r) for r in result if r["grid"]==grid and r["mode"] in MODES}:
            raise ValueError("Missing reserve marker pair")
    return result


def worst_gap(x,y,g,radius):
    """Worst increase of |x-g*| minus |y-g*| over g* in g ± radius."""
    if radius<0:
        raise ValueError("Negative allowance")
    return max(abs(x-z)-abs(y-z) for z in (g-radius,g+radius))


def summarize(rows):
    overall,by_block,sensitivity=[],[],[]
    for mode in all_modes():
        for grid in GRIDS:
            group=[r for r in rows if r["grid"]==grid and r["mode"]==mode]
            if not group:
                continue
            methods=("zero",)+(("clock","two_voltage") if mode in MODES else ())+BASE+PLUS
            for method in methods:
                overall.append(dict(mode=mode,grid=grid,method=method,
                                    **stats(group,method,"observed")))
            for block in BLOCKS2:
                small=[r for r in group if r["block"]==block]
                by_block.append(dict(mode=mode,grid=grid,block=block,n=len(small),
                                **{m:stats(small,m,"observed")["mae"]
                                   if small and m in methods else None
                                   for m in ("zero","clock","two_voltage")+BASE+PLUS}))
            if grid!=0:
                continue
            rivals=[("balance","third"),("peers_fill","straight"),("peers_fill","peers_at")]
            if mode in MODES:
                rivals.append(("balance","two_voltage"))
            for m,k in rivals:
                for current in (0,1,2,5,10,20,50):
                    for pattern in ("independent","shared"):
                        errors=[worst_gap(r[m],r[k],r["observed"],current*r[pattern])
                                for r in group]
                        sensitivity.append(dict(mode=mode,method=m,rival=k,offset_mA=current,
                                                offsets=pattern,worst_mae_gap=mean(errors)))
    return dict(comparison=overall,comparison_blocks=by_block,uncertainty=sensitivity)


def run(replace=False):
    if digest(HERE/"RESERVE.md")!=PLAN2:
        raise ValueError("Check reserve plan")
    original_scores(replace,ROOT,BLOCKS2)
    pred,meters=({key(r):r for r in read(n,ROOT)} for n in ("predictions","readings"))
    rows=measurements(read("legs",ROOT),pred,meters)
    for name,data in dict(contrasts=rows,**summarize(rows)).items():
        write(name,data,replace,ROOT)


if __name__=="__main__":
    cli=ArgumentParser(description=__doc__)
    cli.add_argument("--write",action="store_true")
    run(cli.parse_args().write)
