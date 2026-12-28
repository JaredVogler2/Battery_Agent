"""Optional raw replay. Cumulative upper/lower sums evaluated at rest events."""
from pathlib import Path
import argparse
import sys
from integrate import PARENT, SLOTS, replay, write_or_check

sys.path.insert(0,str(PARENT/'contrast'))
from instrument import events


def recover(folder):
    import numpy as np
    for r in replay.manifest():
        c=int(r['cell'])
        n=1+2*SLOTS.index(int(r['slot']))+int(r['shunt'])
        if (c,n) not in [(46,21),(46,22),(53,23),(53,24)]:
            continue
        _,(t,i,_,v)=replay.phases(r['file'],replay.read_bytes(folder,r))
        t=(t-t[0]).round(7)
        dt=np.diff(t)/7200
        def integ(a):
            return np.r_[0.,np.cumsum(dt*(a[1:]+a[:-1]))]
        def error(a):
            return np.r_[0.,np.cumsum(dt*abs(np.diff(a)))]
        h=t/3600
        q,j=integ(-i*1000),integ(v)
        eq=1.001*error(i*1000)+integ(abs(i))+h
        ej=error(v)+.003*h
        for k,(a,_,_) in enumerate(events(t.tolist(),v.tolist())):
            yield dict(cell=c,cycle=n,index=k,v=float(v[a]),q=float(q[a]),
                       j=float(j[a]),err_q=float(eq[a]),err_j=float(ej[a]))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('folder',type=Path)
    p.add_argument('--write',action='store_true')
    args=p.parse_args()
    write_or_check('moments.csv',recover(args.folder),args.write)
