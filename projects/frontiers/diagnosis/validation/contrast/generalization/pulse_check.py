"""Secondary matched current check where the literal Cui detector gives both levels."""
from argparse import ArgumentParser
from pathlib import Path
from study import HERE,BLOCKS,read,write,clocks,label,pair
from reserve_analysis import ROOT,BLOCKS2


def eligible(root,blocks):
    data={(int(r["cycle"]),int(r["branch"])):r for r in read("literal",root)
          if r["h"] and float(r["h"])>0 and float(r["j"])>0}
    for b in blocks:
        for mode in ("C","W"):
            i,j=pair(b,mode)
            for p in (1,2,3):
                if (i,p) in data and (j,p) in data:
                    yield b,mode,p,(data[i,p],data[j,p])


def compute(root,blocks):
    data={(int(r["cycle"]),int(r["branch"])):r for r in read("pulse_meter",root)}
    nominal={r["mode"]:float(r["ma"]) for r in read("predictions",root)}
    for b,mode,p,obs in eligible(root,blocks):
        n1,n2=pair(b,mode)
        m1,m2=data[n1,p],data[n2,p]
        h1,h2,j1,j2,t1,t2=(float(r[v]) for v in ("h","j","end") for r in obs)
        ma=nominal[mode]
        q1,q2=float(m1["own"]),float(m2["own"])
        z1,z2=float(m1["common"]),float(m2["common"])
        yield dict(block=b,mode=mode,branch=p,**clocks(ma,h1,h2,j1,j2,t1,t2),
                   share=label(q1,q2,z1,z2,j1,j2),
                   nominal=label(q1,q2,ma*h1,ma*h2,j1,j2))


def extract(cache,root,blocks):
    import raw
    raw.verify_seal(root)
    paths={r["cycle"]:cache/r["filename"] for r in raw.manifest(cache,blocks)}
    for block in blocks:
        batch={}
        for b,mode,p,obs in eligible(root,(block,)):
            for n,rec in zip(pair(b,mode),obs):
                if n not in batch:
                    batch[n]=raw.raw_file(paths[n],n,mode=="W",True)
                t,v,z=batch[n]
                # Linear combination before interpolation. These two metered
                # channels never affect the time, voltage or event selection.
                q=raw.prefix(t,z[p])
                avg=raw.prefix(t,z[1:].mean(axis=0))
                results=dict(cycle=n,branch=p)
                for name,delivery in (("own",q),("common",avg)):
                    anchors=raw.instrument.summarize(list(t),list(v[p-1]),levels=raw.ANCHORS,
                                                     delivery=delivery)
                    x,y=(anchors[level] for level in raw.ANCHORS)
                    if abs(y.h-x.h-float(rec["h"]))>1e-8 or abs(y.j-x.j-float(rec["j"]))>1e-8:
                        raise ValueError("Literal interval differs")
                    results[name]=float(y.d-x.d)
                yield results


def run(cache=None,replace=False,first_only=False):
    for root,blocks in ((HERE,BLOCKS),(ROOT,BLOCKS2)):
        if cache is not None:
            write("pulse_meter",extract(cache,root,blocks),replace,root)
        write("pulse",compute(root,blocks),replace,root)
        if first_only:
            break


if __name__=="__main__":
    cli=ArgumentParser(description=__doc__)
    cli.add_argument("--cache",type=Path)
    cli.add_argument("--first-only",action="store_true")
    cli.add_argument("--write",action="store_true")
    args=cli.parse_args()
    run(args.cache,args.write,args.first_only)
