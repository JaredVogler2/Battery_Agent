"""Directional and temporal stability of the B5 switch annotations.

See AAU analysis/meas2.py step_times and lab_data/resistor_tests/README.md.
First reproduce the absolute three-step maximum, then vary the temporal scale.
"""
import argparse
from bisect import bisect_left, bisect_right
from pathlib import Path
from statistics import median
from extract import verify, raw, report

SEARCH = {4500:(30,-1), 11700:(30,1), 15370:(100,-1), 22580:(100,1)}
SPANS = (0, 5, 15, 30, 45, 60)


def summarize(times, values, center, span):
    # Raw source time, strict inequalities as in the authors' code.
    first = bisect_right(times, center-120)
    last = bisect_left(times, center+120)
    if span:
        candidates = [(j, median(values[j:j+span])-median(values[j-span:j]))
                      for j in range(first+span,last-span+1)]
    else:
        candidates = [(j+1, values[j+3]-values[j]) for j in range(first,last-3)]
    j, value = max(candidates,key=lambda q:abs(q[1]))
    return dict(center_s=center, span_samples=span, peak_s=times[j], observed_mV=round(value*1000, 6))


def windows(paths):
    t, y, _ = raw(paths['B5'])
    times = [v-13750 for v in t]
    # Nonoverlapping 240 s blocks. Omit first 240 s, partial final block,
    # and any block intersecting the four source search intervals.
    centers = [s for s in range(360, int(times[-1])-119, 240)
               if all(abs(s-z) >= 240 for z in SEARCH)]
    return [summarize(times,y,c,s) for c in list(SEARCH)+centers for s in SPANS]


def annotation(archive):
    for r in archive:
        if r['center_s'] not in SEARCH:
            continue
        ohm, sign = SEARCH[r['center_s']]
        control = [abs(z['observed_mV']) for z in archive
                   if z['center_s'] not in SEARCH and z['span_samples']==r['span_samples']]
        yield dict(**r, ohm=ohm, intended_dV_sign=sign, correct_sign=int(sign*r['observed_mV']>0),
                   controls=len(control), as_large=sum(c>=abs(r['observed_mV']) for c in control),
                   max_control_mV=max(control))


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('folder', type=Path)
    ap.add_argument('--write', action='store_true')
    args = ap.parse_args()
    summaries = windows(verify(args.folder, False))
    report('timing_windows', summaries, args.write)
    report('annotation',list(annotation(summaries)), args.write)
