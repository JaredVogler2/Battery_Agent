"""Integrate each leg and place reproducible charge and voltage landmarks."""
import argparse
import csv
import io
from math import isfinite
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent
sys.path.insert(0, str(PARENT))
sys.path.insert(0, str(PARENT/'intervention'))
from comparison import SLOTS
import replay

UP = tuple(range(3700, 4200, 50))
DOWN = tuple(range(3400, 4100, 50))
AMPS = (1200, 1050, 900, 750, 600)


def landmark(data, up, scale):
    """Rows are cumulative projections from the charge end, or from discharge start.

    The charge segment includes the sample interval from its first rise to its
    final sample. Integrate by trapezoids, then interpolate cumulative integrals.
    """
    import numpy as np
    sec, amp, _, volts = data
    h = (sec-sec[0])/3600

    def area(x):
        return np.r_[0., np.cumsum(np.diff(h)*(x[1:]+x[:-1])*.5)]

    q, j = area(amp*(1000 if up else -1000)), area(volts)
    spread = np.r_[0., np.cumsum(np.diff(h)*abs(np.diff(amp))*500)]
    cols = np.column_stack((q, j, h, spread, amp*1000))
    if up:
        cols[:, 0:4] = cols[-1, 0:4]-cols[:, 0:4]
    out = {'all': cols[0 if up else -1]}

    def locate(key, x):
        inds = np.flatnonzero(x >= 0)
        if len(inds) and (n := inds[0]):
            z = -x[n-1]/(x[n]-x[n-1])
            out[key] = (1-z)*cols[n-1]+z*cols[n]

    for v in (UP if up else DOWN):
        locate(str(v), (volts-v/1000)*(1 if up else -1))
    if up:
        # Use the first taper after reaching 4.15 V, ignoring pre-charge rows.
        for ma in AMPS:
            x = scale*ma-1000*amp
            inds = np.flatnonzero((x >= 0) & (volts >= 4.15))
            if len(inds) and (n := inds[0]) and x[n-1] < 0:
                x[:n-1] = -1
                locate('i'+str(ma), x)
        for mv in (3897, 3903, 3997, 4003):
            locate(str(mv), volts-mv/1000)
    return out


def render(rows):
    output = io.StringIO()
    rows = list(rows)
    w = csv.DictWriter(output, fieldnames=list(rows[0]), lineterminator='\n')
    w.writeheader()
    for row in rows:
        w.writerow({k: round(v, 9) if isinstance(v, float) else v for k, v in row.items()})
    return output.getvalue()


def records(folder):
    for row in replay.manifest()+replay.manifest('random_'):
        cell = int(row['cell'])
        if row['exclude'] or cell == 45:
            continue
        cycle = 2*SLOTS.index(int(row['slot']))+1+int(row['shunt'])
        c, d = replay.phases(row['file'], replay.read_bytes(folder, row))
        scale = 2.4/2.7 if '523' in row['group'] else 1.
        entry = dict(cell=cell, cycle=cycle, group=row['group'].replace('_fit',''),
                     end_mA=float(1000*c[1][-1]), rise_V=float(c[3][0]),
                     fall_V=float(d[3][0]), end_V=float(d[3][-1]),
                     gap_s=float(d[0][0]-c[0][-1]))
        for up, data, keys in ((True, c, ('all', *UP, 3897, 3903, 3997, 4003,
                                           *['i'+str(k) for k in AMPS])),
                               (False, d, ('all', *DOWN))):
            cuts = landmark(data, up, scale)
            for key in map(str, keys):
                marker = ('c' if up else 'd')+key
                attrs = 'qjh'
                if up and (key in {'all', '3900', '4000', '3897', '3903', '3997', '4003'}):
                    attrs += 'bi'
                for k, name in enumerate(attrs):
                    v = float(cuts[key][k]) if key in cuts else None
                    if v is not None and not isfinite(v):
                        raise ValueError(row)
                    entry[marker+name] = v
        yield entry
        if cell % 5 == 0 and cycle == 28:
            print('replayed through cell', cell, file=sys.stderr, flush=True)


def write_or_check(name, rows, write):
    data = render(rows)
    p = HERE/name
    if write:
        p.write_text(data)
    elif p.read_text() != data:
        raise ValueError('stale '+name)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    write_or_check('landmarks.csv', records(args.directory), args.write)
