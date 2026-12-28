"""Separate voltage exposures for the prior, already-scored Cui alternating files."""
from math import fsum
import os
import argparse
import csv
from pathlib import Path
import sys
from source import HERE
from extract import check

PARENT=HERE.parent
sys.path.append(str(PARENT))
import replay


def original(prefix=''):
    result={}
    with (PARENT/(prefix+'features.csv')).open() as f:
        for row in csv.DictReader(f):
            if row['status']=='ok':
                key=tuple(int(row[k]) for k in ('cell','slot','shunt'))
                result[key]=row
    return result


def legs(folder):
    import numpy as np
    for prefix in ('','random_'):
        prev=original(prefix)
        for k,row in enumerate(replay.manifest(prefix)):
            data=replay.read_bytes(Path(folder),row)
            if row['exclude']:
                continue
            key=tuple(int(row[n]) for n in ('cell','slot','shunt'))
            ref=prev[key]
            c,d=replay.phases(row['file'],data)
            qc,vc,hc=replay.integrate(c)
            qd,vd,hd=replay.integrate(d)
            for field,value in [('charge_mAh',qc),('net_mAh',qc+qd),('volt_hours',vc+vd),('active_h',hc+hd)]:
                if abs(float(ref[field])-value)>1.e-7:
                    raise ValueError('F16 mismatch '+field)
            def box(leg):
                t,i,q,v=leg
                h=np.diff(t)/3600
                delta=fsum(h*abs(np.diff(v)))/2
                # Both directions count toward charge gain error.
                throughput=500*fsum(h*(abs(i[:-1])+abs(i[1:])))
                return delta,throughput
            dc,tc=box(c)
            dd,td=box(d)
            yield dict(cell=key[0],slot=key[1],shunt=key[2],charge_h=hc,charge_Vh=vc,
                       charge_delta_Vh=dc,load_delta_Vh=dd,
                       charge_total_mAh=tc,load_total_mAh=td)
            if k%100==0:
                print(prefix,k,flush=True)


def verify(folder,write=False):
    check('cui_legs',list(legs(folder)),write)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('folder',nargs='?',default=os.environ.get('CUI_SOURCE'))
    p.add_argument('--write',action='store_true')
    args=p.parse_args()
    if not args.folder:
        p.error('supply CUI_SOURCE or folder')
    verify(args.folder,args.write)
