"""Exploratory block-level limits for measured excess-share predictions."""
from argparse import ArgumentParser
from statistics import mean,median
from study import read,write,HERE
from reserve_analysis import ROOT


def mad(xs):
    return mean(abs(x-median(xs)) for x in xs)


def summary(g,p):
    errors=[x-y for x,y in zip(p,g,strict=True)]
    return dict(n=len(g),zero=mean(map(abs,g)),two_voltage=mean(map(abs,errors)),
                common_floor=mad(g),spread=mad(p),additive_floor=mad(errors),
                subtract_mean=mean(abs(e-mean(p)) for e in errors))


def calculate(root):
    pairs=read("pairs",root)
    for mode in ("C","W"):
        rows=[r for r in pairs if r["mode"]==mode]
        local=[]
        for b in sorted({int(r["block"]) for r in rows}):
            x=[r for r in rows if int(r["block"])==b]
            group=summary([float(r["share"]) for r in x],
                          [float(r["two_voltage"]) for r in x])
            local.append(group)
            yield dict(mode=mode,block=b,**group)
        yield dict(mode=mode,block="all",n=len(rows),
                   **{k:sum(r["n"]*r[k] for r in local)/len(rows)
                      for k in local[0] if k!="n"})


def run(replace=False):
    for root in (HERE,ROOT):
        write("common",calculate(root),replace,root)


if __name__=="__main__":
    cli=ArgumentParser(description=__doc__)
    cli.add_argument("--write",action="store_true")
    run(cli.parse_args().write)
