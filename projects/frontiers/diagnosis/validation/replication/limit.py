"""Post hoc test of the best possible common positive calibration.

Find an optimistic floor on the largest relative conductance error at two
nominally identical edges. Include clock offsets through the largest observed
offset to a recovered 10 Hz peak. Use the same gated estimator at each offset.
"""
import argparse
from itertools import product
from pathlib import Path
from compare import read
from extract import RUNS, flat, local, probes, raw, report, uniform, verify, windows
from transfer import interval


def wide(paths):
    for run, tag, start, duration, hz in RUNS:
        if run not in ('B2','B3a','B3b'):
            continue
        y, i = uniform(raw(paths[tag]),start,duration,hz)
        for _,ohm,sign,time in probes(run,start):
            if ohm not in (3,10):
                continue
            for shift in range(-5,6):
                k = round(time*hz)+shift
                if not flat(i,k,hz):
                    raise ValueError('unsupported shift')
                yield dict(run=run, ohm=ohm, sign=sign, shift=shift,
                           **windows(local(y,k,hz)))


def floor(a,d):
    """Rest response >= a, dynamic response <= d, both positive.

    Choose latent values and calibration in the investigator's favor.
    If a<=d, this order alone says nothing about a positive lower bound.
    """
    if a <= d:
        return 0.
    return (a-d)/(a+d)


def limits(rows):
    for mode,r,sign in product(('pair','joint'),(3,10),(1,-1)):
        for shift in (0,2,5):
            arr = [row for row in rows if row['ohm']==r and row['sign']==sign and abs(row['shift'])<=shift]
            before = [row for row in arr if row['run']=='B2']
            after = [row for row in arr if row['run']!='B2']
            if not len(before)==len(after)==2*shift+1:
                raise ValueError('missing offset')
            for err in (0.,.1,.3):
                a,_ = interval(before,mode,err)
                _,d = interval(after,mode,err)
                # E.g. true resistance = nominal * (1 + h), with |h|<=tol.
                for tol in (0.,.05):
                    lo,hi = a*(1-tol),d*(1+tol)
                    yield dict(method=mode, ohm=r, sign=sign, clock_s=shift/10,
                               voltage_mV=err, independent_R_fraction=tol,
                               rest_lower=lo, dynamic_upper=hi, relative_error_floor=floor(lo,hi),
                               extra_series_ohm_if_rest_nominal=max(0,r*(a/d-1)) if tol==0 else '')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path,nargs='?')
    parser.add_argument('--write',action='store_true')
    args = parser.parse_args()
    if args.folder:
        report('wide',list(wide(verify(args.folder,False))),args.write)
    report('limit',list(limits(list(read('wide')))),args.write)
