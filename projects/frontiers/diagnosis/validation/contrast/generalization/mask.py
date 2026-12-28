"""Independent branch reconstruction on the second half.

This module uses NumPy and the same raw integration as the first transfer.
For the sparse arm interpolation is offline and includes the last sample.
"""
from argparse import ArgumentParser
from pathlib import Path
import numpy as np
from study import HERE,digest,MODES,pair,write,read
import raw
from reserve_analysis import (PLAN2,ROOT,BLOCKS2,ARMS,GRIDS,BASE,PLUS,all_modes)


def schedule(n,phase):
    if n<2 or phase not in GRIDS:
        raise ValueError("Grid")
    return np.unique(np.r_[0,np.arange(phase,n,64),n-1])


def blind(total,left,right):
    """No input from the target meter."""
    return {"third":total/3.,"peers":(left+right)/2.,"balance":total-left-right}


def sampled(t,carriers,indices,observed):
    """No direct access to missing target values. Time in seconds."""
    if not len(indices)==len(observed) or not indices[0]==0 or not indices[-1]==len(t)-1:
        raise ValueError("Incomplete sparse observations")
    x=t[indices]
    result={"straight":np.interp(t,x,observed)}
    for name,z in carriers.items():
        keep=z.copy()
        keep[indices]=observed
        result[name+"_at"]=keep
        estimate=z+np.interp(t,x,observed-z[indices])
        estimate[indices]=observed
        result[name+"_fill"]=estimate
    return result


def branch(cycle,data,p,grid):
    t,v,z=data
    if isinstance(t,str) or not np.isfinite(v[p]).all():
        return None,None
    indices=schedule(len(t),grid)
    base=blind(z[0],z[1+(p+1)%3],z[1+(p+2)%3])
    extra=sampled(t,base,indices,z[1+p,indices])
    current={"observed":z[1+p],**base,**extra}
    profile=raw.profile(t,v[p],np.array([current[item] for item in ARMS]))
    timing=dict(cycle=cycle,branch=p+1,grid=grid,n=len(t),samples=len(indices),
                fraction=len(indices)/len(t),max_gap_s=float(np.max(np.diff(t[indices]))))
    return profile,timing


def extra_rows(block,files,ma):
    rows,coverage=[],[]
    for grid in GRIDS:
        for p in range(3):
            traces={}
            for cycle in files:
                traces[cycle],g=branch(cycle,files[cycle],p,grid)
                if g is not None:
                    coverage.append(g)
            for mode in all_modes():
                source=mode.replace("_full","")
                i,k=pair(block,source)
                a,b=traces[i],traces[k]
                if a is None or b is None:
                    continue
                if mode.endswith("_full"):
                    spans=np.array([a[2][:,-1],b[2][:,-1]])
                else:
                    _,result=raw.aggregate(a,b,source)
                    if result is None:
                        continue
                    spans=result[0]
                for side,x in enumerate(spans,1):
                    rows.append(dict(block=block,mode=mode,branch=p+1,grid=grid,leg=side,
                                     ma=ma if source=="W" else 640.,h=float(x[0]),j=float(x[1]),
                                     **{name:float(val) for name,val in zip(ARMS,x[2:],strict=True)}))
    return rows,coverage


def run(cache,meters=False,replace=False):
    if digest(HERE/"RESERVE.md")!=PLAN2:
        raise ValueError("Check reserve plan")
    if not meters:
        return raw.run(cache,False,replace,BLOCKS2,ROOT)
    raw.verify_seal(ROOT)
    src=list(raw.manifest(cache,BLOCKS2))
    write("sources",src,False,ROOT)
    paths={r["cycle"]:cache/r["filename"] for r in src}
    ma=raw.protocol(cache)
    pred,lab,checks,legs,timing=[],[],[],[],[]
    for block in BLOCKS2:
        files={n:raw.raw_file(paths[n],n,n>=block+2,True) for n in range(block,block+4)}
        x,y=raw.evaluate(block,files,ma)
        pred.extend(x)
        lab.extend(y)
        checks.extend(raw.current_result(files))
        a,b=extra_rows(block,files,ma)
        legs.extend(a)
        timing.extend(b)
    write("predictions",pred,False,ROOT)
    for name,rows in (("readings",lab),("closure",checks),("legs",legs),("sampling",timing)):
        write(name,rows,replace,ROOT)


if __name__=="__main__":
    cli=ArgumentParser(description=__doc__)
    cli.add_argument("cache",type=Path)
    cli.add_argument("--pass",dest="stage",choices=("voltage","meters"),required=True)
    cli.add_argument("--write",action="store_true")
    args=cli.parse_args()
    run(args.cache,args.stage=="meters",args.write)
