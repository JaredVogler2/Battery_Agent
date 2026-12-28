"""Extract block-level stress scales from the previously pinned Zhao workbook."""
import argparse
import csv
import io
from hashlib import file_digest
from pathlib import Path
from math import sinh
from path_model import K,VT,N

HERE=Path(__file__).resolve().parent


def portions(path):
    import openpyxl
    with (HERE.parent/'sources.csv').open() as f:
        digest=next(r['sha256'] for r in csv.DictReader(f) if r['cache']=='11458587_5.xlsx')
    with path.open('rb') as src:
        if file_digest(src,'sha256').hexdigest()!=digest:
            raise ValueError('unrecognized workbook')
    wb=openpyxl.load_workbook(path,read_only=True,data_only=True)
    seq=wb['Figure 2f'].iter_rows(min_row=2,min_col=3,max_col=4,values_only=True)
    old=None
    values=[]
    elapsed=0.
    integral=0.
    for t,v in seq:
        if t is None or v is None:
            continue
        if old:
            u,w=old
            assert 0<=t-u<.01
            if (v>0)!=(w>0):
                values.append((elapsed,integral,int(w>0)))
                elapsed=0.
                integral=0.
            else:
                elapsed+=t-u
                integral+=(t-u)*(abs(w)+abs(v))*.5
        old=t,v
    values.append((elapsed,integral,int(old[1]>0)))
    wb.close()
    assert len(values)==2*(N+1) and all(v[2]==i%2 for i,v in enumerate(values))
    return values


def rows(values):
    for j in range(0,len(values),20):
        arms=[]
        for k in (0,1):
            h=values[j+k:j+20:2]
            arms.append(sum(t[1] for t in h)/sum(t[0] for t in h))
        n,p=arms
        avg=(n+p)/2
        yield dict(start_pair=j//2+1,mean_half_abs_mV=round(avg*500,5),
                   mean_branch_contrast_mV=round((n-p)*1.e3,5),
                   secant=round(2*K*VT/avg,7),bv=round(K/sinh(avg/(2*VT)),7),
                   neg_bv=round(K/sinh(n/(2*VT)),7),pos_bv=round(K/sinh(p/(2*VT)),7))


def build(path):
    values=list(rows(portions(path)))
    f=io.StringIO()
    w=csv.DictWriter(f,list(values[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(values)
    return f.getvalue()


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('workbook',type=Path)
    p.add_argument('--write',action='store_true')
    o=p.parse_args()
    data=build(o.workbook)
    path=HERE/'stress.csv'
    if o.write:
        path.write_text(data)
    elif path.read_text()!=data:
        raise ValueError('source changed')
