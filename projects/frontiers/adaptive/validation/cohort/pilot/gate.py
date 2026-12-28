"""Falsify a shared inventory band from independent destructive test logs."""
import argparse
import csv
from dataclasses import dataclass
from fractions import Fraction as F
from pathlib import Path

# Input times are seconds after actual first cutoff. All charges are mAh.
L=F(500,3600)
T=F(19800)
Q=F(3400)
U=F(32)
FIELDS='id start_s drift_s r_min_mA r_max_mA stop_s stamp_s q_mAh error_mAh'.split()


@dataclass(frozen=True)
class Box:
    name: str
    lo: F
    t_lo: F   # latest feasible stop at lo
    hi: F
    t_hi: F   # earliest feasible stop at hi


def box(row):
    ident=row['id']
    h,j,r,R,t,eta,q,e=(F(row[key]) for key in FIELDS[1:])
    if not ident or not (min(j,eta,e)>=0 and h>=j and t>=eta and R>=r>3600*L):
        raise ValueError("Invalid protocol "+ident)
    low=max(0,q-e,(t-eta-h-j)*r/3600)
    high=min(Q,q+e,(t+eta-h+j)*R/3600)
    if high<low:
        raise ValueError("Inconsistent charge, start and end "+ident)
    late=min(t+eta,h+j+3600*low/r)
    early=max(t-eta,h-j+3600*high/R)
    return Box(ident,low,late,high,early)


def limits(rows,tol=U,t=T):
    if not rows or len(set(r.name for r in rows))!=len(rows):
        raise ValueError("Need distinct specimens")
    low=max([0]+[r.lo-tol-L*max(0,r.t_lo-t) for r in rows])
    high=min([Q]+[r.hi+tol+L*max(0,t-r.t_hi) for r in rows])
    gap,left,right=max((p.lo-q.hi-L*max(0,p.t_lo-q.t_hi),p.name,q.name)
                       for p in rows for q in rows)
    best=max(F(0),gap/2)
    return best,left,right,((low,high) if best<=tol else None)


def load(path):
    with path.open() as f:
        r=csv.DictReader(f)
        if r.fieldnames!=FIELDS:
            raise ValueError("Missing or unexpected fields")
        return [box(row) for row in r]


def observed():
    """Historical points only. Same graphical tolerances as the span program."""
    p=Path(__file__).resolve().parents[2]/'physical'/'zhang.csv'
    with p.open() as f:
        for t in csv.DictReader(f):
            if t['arm']=='experiment' and t['first_C']=='1':
                h=60*int(t['rest_min'])
                r=Q*F(t['second_C'])
                q=1000*F(t['second_by_difference_Ah'] or t['second_marker_Ah'])
                e=5 if r==Q else 110
                # Deliberately omit a separate stop measurement on these traces.
                yield box(dict(zip(FIELDS,[str(h),h,0,r,r,h+18000,18000,q,e])))


def describe(data):
    need,l,r,band=limits(data)
    print("Minimum symmetric deviation (mAh)",float(need))
    if need>0:
        print("Limiting observations",l,r)
    if band is None:
        print("Incompatible with the assumed 32 mAh band")
    else:
        print("Compatible reference interval at 330 min (mAh)",*(float(x) for x in band))
        print("Compatibility alone cannot validate this recovery model.")


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('logs',type=Path,nargs='?',help='CSV of independent tests')
    args=p.parse_args()
    describe(load(args.logs) if args.logs else list(observed()))
