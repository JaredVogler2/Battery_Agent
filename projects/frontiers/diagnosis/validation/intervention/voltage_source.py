"""Optional Cui replay. Only the comparison and checking paths consume current."""
import argparse
from pathlib import Path
import sys

from comparison import HERE, SLOTS, table
from voltage import marker, indices


def render(folder):
    import numpy as np
    sys.path[:0] = [str(HERE.parent), str(HERE.parent / 'challenge')]
    import replay
    from extract import area, landmarks
    rows = []
    for r in replay.manifest():
        c = int(r['cell'])
        if not 37 <= c <= 56 or c == 45:
            continue
        n = 1+2*SLOTS.index(int(r['slot']))+int(r['shunt'])
        _, (t, i, _, v) = replay.phases(r['file'], replay.read_bytes(folder, r))
        h = (t-t[0])/3600
        # Neither candidate has access to current, resistance, counters, or order.
        raw = marker((h*3600).round(7).tolist(), v.tolist())
        coarse = marker((h*3600).round(7).tolist(), (np.rint(v*100)/100).tolist())
        y = dict(cell=c, cycle=n, h=float(h[-1]),
                 hour=raw.hour if raw else '', ready=raw.ready if raw else '',
                 vh=raw.vh if raw else '', rounded=coarse.hour if coarse else '',
                 anchor='', D='', J='')
        markers = landmarks(i, v)
        if len(markers) != 3 or raw is None:
            raise ValueError('missing marker on a previously complete source')
        def val(x, idx):
            a, b, f = idx
            return float(x[a]+f*(x[b]-x[a]))
        d, j = -1000*area(t, i), area(t, v)
        y.update(anchor=val(h, markers[-1]), D=val(d, markers[-1]), J=val(j, markers[-1]))
        # Added after inspecting the main results. Align the meter with the same
        # voltage-defined step and check two uniform replays with no duplicate times.
        a, b, f, _ = indices((h*3600).round(7).tolist(), v.tolist())
        y.update(aligned_D=val(d, (a,b,f)), aligned_J=val(j, (a,b,f)),
                 pre_A=float(i[b]), post_A=float(i[b+1]))
        sec = t-t[0]
        grid = np.arange(0., sec[-1]+.001, 1.)
        for name, keep in [('first', np.r_[True, np.diff(sec)>0]),
                           ('last', np.r_[np.diff(sec)>0, True])]:
            trace = np.interp(grid, sec[keep], v[keep])
            selected = marker(grid.tolist(), trace.tolist())
            y[name] = selected.hour if selected else ''
        rows.append(y)
    return table(rows)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('folder', type=Path)
    p.add_argument('--write', action='store_true')
    args = p.parse_args()
    data = render(args.folder)
    path = HERE/'markers.csv'
    if args.write:
        path.write_text(data)
    elif data != path.read_text():
        raise ValueError('voltage replay mismatch')
