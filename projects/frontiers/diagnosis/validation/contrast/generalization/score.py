"""Offline F16 transfer comparison. Read only aggregate interval data."""
from argparse import ArgumentParser
from statistics import mean
from collections import Counter
from study import (read,write,short_ratio,statistics,label,HERE,BLOCKS,MODES,
                   PLAN,ORIGINAL,clocks,digest)

METHODS=("zero","clock","two_time","two_voltage","branch_mean","source_pack")


def key(r):
    return int(r["block"]),r["mode"],int(r["branch"])


def compare(row,meter):
    """All signs refer to discharge-positive mA. g2 minus g1 in mS."""
    block,mode,p=key(row)
    if key(meter)!=key(row):
        raise ValueError("Meters must be aligned by block, mode and branch")
    ma,h1,h2,j1,j2,t1,t2=(float(row[k]) for k in
                         ("ma","h1","h2","j1","j2","end1","end2"))
    estimates=clocks(ma,h1,h2,j1,j2,t1,t2)
    if any(abs(estimates[m]-float(row[m]))>1e-3 for m in estimates):
        raise ValueError("Prediction inconsistent with archived landmark summary")
    values={m:float(row[m]) for m in estimates}
    b=[]
    for i in (1,2):
        q=[float(meter[f"p{k}_{i}"]) for k in (1,2,3)]
        b.append((q[p-1],mean(q),q[p%3],float(meter[f"total_{i}"])/3))
    (q1,q2),(r1,r2),(s1,s2),(z1,z2)=zip(*b)
    m1,m2=ma*h1,ma*h2
    share=label(q1,q2,r1,r2,j1,j2)
    nominal=label(q1,q2,m1,m2,j1,j2)
    rotated=label(s1,s2,r1,r2,j1,j2)
    # Exact decomposition on the same time/voltage windows.
    den=j2 if h1>h2 else j1
    charge=(q1-q2)/den
    timing=(m1-r1-m2+r2)/den
    scales=(1-j1/den)*(q1-r1)/j1+(j2/den-1)*(q2-r2)/j2
    if abs(charge+timing+scales-values["two_voltage"]+share)>1e-3:
        raise ValueError("Charge decomposition failure")
    return dict(block=block,mode=mode,branch=p,share=share,nominal=nominal,rotated=rotated,
                zero=0.,**values,branch_mean=short_ratio(r1,r2,j1,j2),
                source_pack=short_ratio(z1,z2,j1,j2),
                charge=charge,timing=timing,scales=scales)


def stats(rows,method,target):
    x=[r[method] for r in rows]
    y=[r[target] for r in rows]
    return dict(**statistics(x,y),
                miss75at10=sum(abs(t)>=10 and (abs(p)<7.5 or t*p<=0) for p,t in zip(x,y)),
                false75at10=sum(abs(t)<10 and abs(p)>=7.5 for p,t in zip(x,y)))


def tables(pairs,blocks=BLOCKS):
    overall,local,decomposition=[],[],[]
    for mode in MODES:
        rows=[x for x in pairs if x["mode"]==mode]
        if not rows:
            continue
        primary="nominal" if mode=="C_to_W" else "share"
        for target in ("share","nominal","rotated"):
            for method in METHODS:
                overall.append(dict(mode=mode,target=target,primary=int(target==primary),
                                    method=method,**stats(rows,method,target)))
        for block in blocks:
            group=[r for r in rows if r["block"]==block]
            local.append(dict(mode=mode,block=block,target=primary,n=len(group),
                              **{m:stats(group,m,primary)["mae"] if group else None
                                 for m in METHODS}))
        decomposition.append(dict(mode=mode,n=len(rows),
                             **{m:mean(abs(r[m]) for r in rows)
                                for m in ("charge","timing","scales")},
                             combined=stats(rows,"two_voltage","share")["mae"]))
    return {"scores":overall,"blocks":local,"decomposition":decomposition}


def run(replace=False,root=HERE,blocks=BLOCKS):
    if digest(HERE/"PLAN.md")!=PLAN or digest(HERE.parent/"instrument.py")!=ORIGINAL:
        raise ValueError("Review plan and original instrument digest")
    for r in read("seal",root):
        if digest(root/r["name"])!=r["sha256"]:
            raise ValueError("Voltage seal changed")
    x=read("predictions",root)
    y=read("readings",root)
    intended=[(b,m,i) for b in blocks for m in MODES for i in range(1,4)]
    if Counter(map(key,x))!=Counter(intended):
        raise ValueError("Wrong planned roster")
    valid=[r for r in x if r["valid"]=="1"]
    if Counter(map(key,valid))!=Counter(map(key,y)):
        raise ValueError("Inconsistent coverage")
    meters={key(r):r for r in y}
    data=[compare(r,meters[key(r)]) for r in valid]
    for name,rows in dict(pairs=data,**tables(data,blocks)).items():
        write(name,rows,replace,root)


if __name__=="__main__":
    cli=ArgumentParser(description=__doc__)
    cli.add_argument("--write",action="store_true")
    run(cli.parse_args().write)
