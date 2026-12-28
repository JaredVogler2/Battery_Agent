"""Exploratory strong controls for the two stop conventions, by cell."""
from statistics import median, mean
import sys

from comparison import HERE, fit, grouped, run, table
from readout import estimates

sys.path.append(str(HERE.parent))
from validation import oracle


def comparisons():
    data = [r for r in estimates() if r['first_test']==2 and r['group']!='pilot']
    for key, cells in grouped(data, ('group',)):
        for scope in ('all', 'strong'):
            rows = [r for r in cells if scope=='all' or r['kind']=='strong']
            for signal in ('voltage', 'end', 'aligned'):
                errors = dict(direct=[], linear=[], codebook=[])
                for info, test in grouped(rows, ('cell',)):
                    train = [r for r in rows if r['cell']!=info['cell']]
                    a, b = fit([(r[signal], r['truth']) for r in train])
                    centres = {y: median(r[signal] for r in train if r['truth']==y)
                               for y in sorted({r['truth'] for r in train})}
                    for r in test:
                        t = r[signal]
                        errors['direct'].append(abs(max(t, 0)-r['truth']))
                        errors['linear'].append(abs(max(a+b*t, 0)-r['truth']))
                        nearest = min(centres, key=lambda y: abs(t-centres[y]))
                        errors['codebook'].append(abs(nearest-r['truth']))
                yield dict(**key, scope=scope, signal=signal, n=len(rows),
                           **{k: mean(x) for k, x in errors.items()},
                           **{k+'_max': max(x) for k, x in errors.items()},
                           oracle=oracle([dict(loss=r[signal], truth=r['truth']) for r in rows]))


def gains():
    data = [r for r in estimates() if r['first_test']==2 and r['kind']=='strong']
    for key, rows in grouped(data, ('group', 'cell')):
        errors = {k: mean(abs(max(r[k], 0)-r['truth']) for r in rows)
                  for k in ('voltage', 'rounded', 'aligned', 'end', 'both')}
        yield dict(**key, **errors, gain=errors['end']-errors['voltage'])


def report():
    return dict(calibration=table(list(comparisons())), gains=table(list(gains())))


if __name__ == '__main__':
    run(report())
