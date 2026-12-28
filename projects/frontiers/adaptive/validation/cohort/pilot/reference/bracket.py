"""Monotonicity-only reference bracket from independent actual stop observations.

Inputs use seconds and mAh. No first-stop equation, old study data, nominal
start time, nominal current, upper slope or missing-message inference.
"""
from argparse import ArgumentParser
from dataclasses import dataclass
from fractions import Fraction as F
import csv

from files import save


@dataclass(frozen=True)
class Stop:
    identity:str
    end:F
    stamp:F
    delivered:F
    error:F


def bracket(rows,age=F(19800),mismatch=F(32),cap=F(3400)):
    """Exact reference limits for this relaxed observation model."""
    if not rows or len({r.identity for r in rows})!=len(rows):
        raise ValueError("Need unique observations")
    if min(age,mismatch)<0 or cap<=0:
        raise ValueError("Invalid assumptions")
    nodes=[]
    for r in rows:
        if not r.identity or min(r.stamp,r.error,r.end-r.stamp)<0:
            raise ValueError("Invalid observations")
        q0=max(0,r.delivered-r.error)
        q1=min(cap,r.delivered+r.error)
        if q0>q1:
            raise ValueError("Charge interval outside capacity")
        nodes.append((r.end+r.stamp,max(0,q0-mismatch),
                      r.end-r.stamp,min(cap,q1+mismatch)))
    if any(l>h and t<=s for t,l,_,_ in nodes for _,_,s,h in nodes):
        raise ValueError("No common monotone reference")
    lower=max([0]+[l for t,l,_,_ in nodes if t<=age])
    upper=min([cap]+[h for _,_,s,h in nodes if s>=age])
    return lower,upper


def demo():
    for name,observed in (
            ("tight",[(19765,695),(19835,705)]),
            ("threshold",[(19765,692),(19835,708)]),
            ("wide",[(19765,680),(19835,720)]),
            ("straddle",[(19775,695),(19825,705)]),
            ("challenge",[(19765,760),(19835,770)])):
        observations=[Stop(str(i),F(t),F(30),F(q),F(10))
                      for i,(t,q) in enumerate(observed)]
        lo,hi=bracket(observations)
        yield dict(synthetic=name,end1_s=observed[0][0],mAh1=observed[0][1],
                   end2_s=observed[1][0],mAh2=observed[1][1],stamp_s=30,meter_mAh=10,
                   mismatch_mAh=32,lo=lo,hi=hi,width=hi-lo)


def run(write=False):
    save("brackets",demo(),write)


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true")
    p.add_argument("--logs",help="CSV with id,end_s,stamp_s,q_mAh,error_mAh")
    args=p.parse_args()
    if args.logs:
        with open(args.logs) as f:
            records=[Stop(r["id"],*(F(r[x]) for x in
                                    ("end_s","stamp_s","q_mAh","error_mAh")))
                     for r in csv.DictReader(f)]
        print("Reference bounds, mAh",*(float(t) for t in bracket(records)))
    else:
        run(args.write)
