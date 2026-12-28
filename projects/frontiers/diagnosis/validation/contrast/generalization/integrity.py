"""Pairwise, interval-mean meter uncertainty after imposing current balance.

This is an interpretation check on observed current estimates. It does not
estimate sensor specifications or require common offsets across episodes.
"""
from argparse import ArgumentParser
from statistics import mean
from study import read,write,HERE,MODES
from reserve_analysis import ROOT
from score import key


def correction(k,eta):
    """Exact bounds on a branch's correction relative to measured mean share, mA."""
    if eta<0:
        raise ValueError("Negative error allowance")
    if abs(k)>4*eta:
        return None

    def upper(delta):
        low,high=max(-3*eta,delta-eta),min(3*eta,delta+eta)
        y=max(low,min(high,-eta))
        return min(eta,y+2*eta)-y/3
    return -upper(-k),upper(k)


def interval(g,deltas,factors,eta):
    bounds=[correction(k,eta) for k in deltas]
    if None in bounds:
        return None
    (l1,u1),(l2,u2)=bounds
    c1,c2=factors
    return g+c2*l2-c1*u1,g+c2*u2-c1*l1


def limits(g,deltas,factors):
    """Smallest eta compatible with KCL, then with no change, to numeric precision."""
    floor=max(map(abs,deltas))/4
    a,b=floor,max(floor,1.)
    def admits_zero(t):
        lo,hi=interval(g,deltas,factors,t)
        return lo<=0<=hi
    while not admits_zero(b):
        b*=2.
    for _ in range(60):
        m=(a+b)*.5
        if admits_zero(m):
            b=m
        else:
            a=m
    return floor,b


def analyze(root):
    predictions={key(r):r for r in read("predictions",root)}
    values={key(r):float(r["share"]) for r in read("pairs",root)}
    for row in read("readings",root):
        p=predictions[key(row)]
        h=[float(p["h"+i]) for i in "12"]
        factors=[t/float(p["j"+i]) for t,i in zip(h,"12")]
        deltas=[(float(row["total_"+i])-sum(float(row[f"p{a}_{i}"]) for a in (1,2,3)))/t
                for t,i in zip(h,"12")]
        g=values[key(row)]
        floor,null=limits(g,deltas,factors)
        a,b=interval(g,deltas,factors,floor+10.)
        yield dict(block=row["block"],mode=row["mode"],branch=row["branch"],
                   share=g,delta1=deltas[0],delta2=deltas[1],floor=floor,
                   null=null,slack=null-floor,lo_plus10=a,hi_plus10=b)


def run(replace=False):
    for root in (HERE,ROOT):
        write("integrity",analyze(root),replace,root)


if __name__=="__main__":
    cli=ArgumentParser(description=__doc__)
    cli.add_argument("--write",action="store_true")
    run(cli.parse_args().write)
