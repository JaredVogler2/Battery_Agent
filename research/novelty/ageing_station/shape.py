"""Retrospective local registration stress, independent of discharge endpoints."""
import argparse
from bisect import bisect_left
import csv
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from ageing_clock import extract


def fits(root):
    curves={n:extract(n,root)[1:] for n in (9339,9386,9494)}
    for old,new in ((9339,9386),(9386,9494)):
        q0,v0=curves[old]
        q1,v1=curves[new]
        def error(a,b,d):
            return 1000*sum(abs(v0[bisect_left(q0,j/1000+d)]-v1[bisect_left(q1,j/1000)])
                            for j in range(a,b))/(b-a)
        for a,b in ((20,90),(120,250)):
            loss,shift=min((error(a,b,j/10000),j) for j in range(-100,1001))
            yield dict(old=old,new=new,start_mAh=a,stop_mAh=b,shift_mAh=shift/10,
                       fit_mae_mV=round(loss,4),late_mae_mV=round(error(500,1000,shift/10000),4))


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('folder',type=Path)
    p.add_argument('--write',action='store_true')
    args=p.parse_args()
    rows=list(fits(args.folder))
    out=HERE/'shape.csv'
    if args.write:
        with out.open('w') as f:
            w=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
            w.writeheader()
            w.writerows(rows)
    with out.open() as f:
        assert list(csv.DictReader(f))==[{k:str(x) for k,x in r.items()} for r in rows]
    print(out.read_text())
