"""Cell 66 only. Optional raw replay of the voltage-only stop on the 400-ohm pilot."""
from pathlib import Path
from hashlib import sha256
import argparse

from voltage import marker
from comparison import table, read, HERE


def render(path):
    import numpy as np
    import pandas as pd
    expected = next(r for r in read('challenge/files.csv') if r['cell']=='66')
    if sha256(path.read_bytes()).hexdigest() != expected['sha256']:
        raise ValueError('wrong cell-66 source')
    matrix = pd.read_csv(path, header=None, dtype=float).values
    rows = []
    for n in range(400):
        part = matrix[:, 3*n:3*n+3]
        t, _, v = part[~np.isnan(part).all(axis=1)].T
        stop = marker((t-t[0]).tolist(), v.tolist())
        rows.append(dict(cell=66, cycle=n+1, hour=stop.hour if stop else '',
                         ready=stop.ready if stop else ''))
    return table(rows)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('file', type=Path)
    p.add_argument('--write', action='store_true')
    args = p.parse_args()
    data = render(args.file)
    path = HERE/'pilot.csv'
    if args.write:
        path.write_text(data)
    elif data != path.read_text():
        raise ValueError('pilot mismatch')
