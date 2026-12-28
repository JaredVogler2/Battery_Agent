"""Supplemental C101 diagnostic on previously analyzed rests.

Use 4 s to 5 s, freeze the C101 coefficients at H=2.3, use nearest
past readings with and without enforcing that they lie in that
window. Compare with the identical three-point rule from C98.
Use the same four test cells, screens and weighting as in C98.
Also count absolute wins per pause. No tuning and no new cells.
"""
import os
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'projects'/'charging'/'scripts'))
from rest_records import lfp,sodium
from rest_forecast import primary,select,summary,groups
from rest_four import CASES

H,X,Y,C,D,E = map(float,CASES[1][:6])


def run(data):
    for r in data:
        if r['direction']!='discharge':
            continue
        info=primary(r)
        if info is None:
            continue
        _,triple,target=info
        anchor,_,_=select(r,4000,1000)
        lags=r['t'][anchor]-r['t'][:anchor]
        changes=r['v'][anchor]-r['v'][:anchor]
        def predict(force):
            subset=lags<=2300 if force else np.ones(len(lags),bool)
            j=[np.argmin(abs(lags[subset]-z*1000)) for z in (X,Y,H)]
            x,y,h=changes[subset][j]
            return abs(C*x-D*y+E*h-target),lags[subset][j[-1]]
        near,lag=predict(False)
        inside,t=predict(True)
        yield dict(source=r['source'],cell=r['cell'],file=r['file'],triple=abs(triple-target),
                   nearest=float(near),inside=float(inside),actual_ms=float(t),outside=int(lag>2300))


def main():
    block=list(run(lfp(Path(os.environ['A123_ROOT']))))+list(run(sodium(Path(os.environ['MONIKES_ROOT']))))
    for key,rows in groups(block,'source','cell'):
        print(*key,summary(rows,('triple','nearest','inside','actual_ms')),
              'earlier_than_window',sum(r['outside'] for r in rows),
              'inside_wins',sum(r['inside']<r['triple'] for r in rows))


if __name__=='__main__':
    main()
