"""Optional CALCE step extracts. Requires NumPy and openpyxl, no network."""
import argparse
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
AMPS = (.11, .22, .55, 1.10, 1.65, 2.20)


def discharges(row, data):
    """Only active discharge steps. Approximate the first sample interval by hold."""
    import numpy as np
    ix, t, st, step, cycle, i, v, _, d = data
    breaks = (np.diff(step) != 0) | (np.diff(cycle) != 0)
    starts = np.r_[0, 1 + np.flatnonzero(breaks), len(ix)]
    for a, z in zip(starts, starts[1:]):
        if min(i[a:z]) > -.05:
            continue
        if not a or min(st[a:z]) < 0 or min(np.diff(t[a:z]), default=0.) < 0:
            raise ValueError('missing start or invalid clock')
        h = np.diff(t[a:z]) / 3600.
        lead = st[a] / 3600.

        def area(x):
            return float(lead*x[a] + np.dot(h, .5*(x[a:z-1]+x[a+1:z])))

        nominal = min(AMPS, key=lambda r: abs(float(np.median(i[a:z]))+r))
        drift = float(max(abs(i[a:z]+nominal)))
        yield dict(cell=row['cell'], pos=row['pos'], cycle=int(cycle[a]), step=int(step[a]),
                   rows=int(z-a), A=nominal, dev_A=drift, h=float(lead+sum(h)),
                   J=area(v), D=1000*float(d[z-1]-d[a-1]), meter=-1000*area(i),
                   first_V=float(v[a]), last_V=float(v[z-1]),
                   lead_s=float(st[a]), start_gap_s=float(t[a]-t[a-1]),
                   step_drift_s=float(st[z-1]-st[a]-t[z-1]+t[a]))


def render(folder):
    sys.path.insert(0, str(HERE.parent / 'extension'))
    from extract import history, manifest, path_for, rounded
    out = []
    for row in manifest():
        if int(row['cell']) not in (3, 9):
            continue
        data, _, _ = history(path_for(folder, row))
        out.extend(discharges(row, data))
    return rounded(out)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('folder', type=Path)
    p.add_argument('--write', action='store_true')
    args = p.parse_args()
    result = render(args.folder)
    output = HERE / 'rates.csv'
    if args.write:
        output.write_text(result)
    elif output.read_text() != result:
        raise ValueError('CALCE aggregate mismatch')
