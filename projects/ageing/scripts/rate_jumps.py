"""A58. Retrospective adjacent temperature changes in accepted Samsung visits."""
import argparse
from pathlib import Path

import numpy as np

from cycling_energy import artifact
from rate_extract import load
from rate_visits import cohorts, RATES


def jumps(dt_s, temperatures):
    """Count adjacent steps, including the first from sample zero.

    Peak means largest absolute step, earliest on ties. Reversals count changes
    of sign between successive steps in the subsequence with magnitude >2 °C.
    """
    dt, t = np.asarray(dt_s, dtype=float), np.asarray(temperatures, dtype=float)
    if (dt.ndim != 1 or not len(dt) or t.shape != (len(dt)+1,)
            or not np.isfinite(dt).all() or not np.isfinite(t).all() or dt.min() <= 0):
        raise ValueError('expected positive sample durations and one more temperature')
    # Remove binary subtraction noise at exact decimal thresholds and ties.
    steps = np.round(np.diff(t), 9)
    magnitude = abs(steps)
    i = int(magnitude.argmax())
    big = steps[magnitude > 2]
    return dict(intervals=len(dt), gt1=int(np.count_nonzero(magnitude > 1)), gt2=len(big),
                gt3=int(np.count_nonzero(magnitude > 3)), up_gt2=int(np.count_nonzero(big > 0)),
                reversals_gt2=int(np.count_nonzero(np.diff(np.signbit(big)))),
                peak_end_index=i+1, peak_end_s=float(dt[:i+1].sum()),
                peak_dt_s=float(dt[i]), peak_delta_C=float(steps[i]),
                peak_from_C=float(t[i]), peak_to_C=float(t[i+1]))


def selected(audit):
    """Repeat selection is per visit. An invalid temperature removes all three rates."""
    for cohort, cell, batch in cohorts(audit):
        if cohort not in ('primary', 'first'):
            continue
        for _, v in batch:
            if any(int(v[k]['bad_temp']) for k in RATES):
                continue
            for k in RATES:
                r = v[k]
                key = dict(cohort=cohort, cell=cell, folder=r['folder'],
                           cycle=v['one']['cycle'], rate=k, role=r['role'],
                           source_cycle=r['cycle'])
                yield key, r


def rows(audit, curves):
    for key, r in selected(audit):
        h, _, _, temp = curves[r['record']]
        if len(h)+1 != int(r['samples']):
            raise ValueError('sample count mismatch')
        yield dict(**key, **jumps(h*3600, np.r_[float(r['start_C']), temp]))


def run(raw, write=False):
    audit, curves = load(raw)
    artifact('audit', audit, False, 'rates')
    data = list(rows(audit, curves))
    artifact('jumps', data, write, 'shared')
    for cohort in ('primary', 'first'):
        batch = [r for r in data if r['cohort'] == cohort]
        print(cohort, sum(r['gt2'] > 0 for r in batch), 'of', len(batch),
              'traces with an adjacent change over 2 °C')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--raw', required=True, type=Path)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    run(args.raw, args.write)
