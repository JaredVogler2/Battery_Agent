"""Concealed baseline paired-discharge test. Standard-library replay."""
import argparse
import csv
import io
from collections import defaultdict
from math import fsum
from pathlib import Path
from statistics import mean, median
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SLOTS = (1000, 900, 800, 700, 600, 500, 400, 300, 200, 100, 50, 30, 20, 10)
CONTRASTS = {50: ((25, 26), (26, 28)), 10: ((19, 20), (20, 22)),
             30: ((16, 24), (22, 26)), 50/3: ((16, 22), (24, 26))}


class Signal(NamedTuple):
    D: float  # delivered mAh
    J: float  # voltage exposure V h
    H: float  # hours


def divide(a, b):
    return a / b if b else None


def probe(a, b, d):
    """Two anonymous summaries, known conductance increment. Signed mS."""
    return divide(b.D - a.D + d*b.J, a.J - b.J)


def clock_only(h1, h2, d, ma):
    """Requires a supplied effective terminal current in mA."""
    return divide(ma*(h2-h1)/3.7 + d*h2, h1-h2)


def known_off(a, b):
    """Additional conductance on b, assuming reference a has zero bypass."""
    return (a.D-b.D) / b.J


def truth(cycle):
    return 0. if cycle % 2 else 1000 / SLOTS[(cycle-1)//2]


def read(name):
    with (ROOT / name).open() as f:
        return list(csv.DictReader(f))


def dynamic():
    groups = defaultdict(dict)
    for r in read('challenge/training.csv'):
        c, n = int(r['cell']), int(r['cycle'])
        assert float(r['ohms'] or 0) == (0 if n % 2 else SLOTS[n//2 - 1])
        for suffix in ('1', '2', '3'):
            signal = Signal(*(float(r[k+suffix]) for k in 'DJH'))
            groups[suffix][c, n] = signal
        groups['3-1'][c, n] = Signal(*(b-a for a, b in zip(groups['1'][c, n], signal)))
        groups['full'][c, n] = Signal(float(r['delivered']), float(r['J']),
                                      float(r['seconds'])/3600)
    return groups


def constant():
    def key(r):
        return int(r['cell']), 1 + 2*SLOTS.index(int(r['slot'])) + int(r['shunt'])
    legs = {key(r): r for r in read('extension/cui_legs.csv')}
    groups = defaultdict(dict)
    for r in read('features.csv'):
        c, n = key(r)
        if c > 36 or r['status'] != 'ok' or r['end_ok'] != '1':
            continue
        leg = legs[c, n]
        groups['CC811' if c <= 32 else 'CC523'][c, n] = Signal(
            float(r['charge_mAh'])-float(r['net_mAh']),
            float(r['volt_hours'])-float(leg['charge_Vh']),
            round((float(r["active_h"])-float(leg["charge_h"]))*3600)/3600)
    return groups


def grouped(items, keys):
    groups = defaultdict(list)
    for row in items:
        groups[tuple(row[k] for k in keys)].append(row)
    for key, rows in groups.items():
        yield dict(zip(keys, key)), rows


def fit(xy):
    x, y = zip(*xy)
    u, v = mean(x), mean(y)
    slope = fsum((a-u)*(b-v) for a, b in xy) / fsum((a-u)**2 for a in x)
    return v-u*slope, slope


def other_cells(records, c):
    controls = [s for (cc, n), s in records.items() if cc != c and n % 2]
    return (median(s.D for s in controls), median(s.H for s in controls),
            median(s.D/s.H for s in controls))


def paired(records, name):
    cells = sorted({c for c, n in records})
    for d, choices in CONTRASTS.items():
        low, high = (truth(i) for i, j in choices)
        assert all(abs(truth(j)-truth(i)-d) < 1e-8 for i, j in choices)
        for cell in cells:
            q, h, ma = other_cells(records, cell)
            alpha, beta = fit([((q-records[c, i].D)/records[c, i].J, truth(i))
                               for c in cells if c != cell for i, j in choices])
            for i, j in choices:
                a, b = records[cell, i], records[cell, j]
                diff = a.J - b.J
                true = truth(i)
                residual = b.D - a.D + d*b.J - true*diff
                y = (q-a.D)/a.J
                mid = (low+high)/2
                out = dict(series=name, d=d, cell=cell, first=i, second=j, truth=true,
                           midpoint=mid, exposure=diff, mismatch=residual,
                           budget=abs(diff)*(high-low)/2, gain=divide(b.J, abs(diff)),
                           pair=probe(a, b, d),
                           fixed=divide((b.D-a.D)/3.7+d*b.H, a.H-b.H),
                           single=y, calibrated=alpha+beta*y, guess=mid)
                if not name.startswith('CC'):
                    out.update(clock=clock_only(a.H, b.H, d, ma),
                               single_clock=ma*(h-a.H)/(3.7*a.H),
                               single_V=ma*(h-a.H)/a.J,
                               pair_V=divide(ma*(b.H-a.H)+d*b.J, diff))
                yield out


def reference(records, name):
    for cell in sorted({c for c, _ in records}):
        q, h, ma = other_cells(records, cell)
        for n in range(2, 29):
            base = n-1 if n % 2 == 0 else n-2
            if (cell, n) not in records or (cell, base) not in records:
                continue
            f, a, b = records[cell, 1], records[cell, base], records[cell, n]
            tag = 'ordinary' if n % 2 else 'strong' if n >= 20 else 'weak'
            row = dict(series=name, kind=tag, cell=cell, cycle=n, truth=truth(n),
                       recent=known_off(a, b), initial=known_off(f, b),
                       other=(q-b.D)/b.J, recent_fixed=(a.D-b.D)/(3.7*b.H))
            if not name.startswith('CC'):
                row.update(recent_clock=ma*(a.H-b.H)/(3.7*b.H),
                           recent_V=ma*(a.H-b.H)/b.J, other_clock=ma*(h-b.H)/(3.7*b.H),
                           initial_clock=ma*(f.H-b.H)/(3.7*b.H))
            yield row


def score(rows, keys, methods_start):
    for key, group in grouped(rows, keys):
        for method in list(group[0])[list(group[0]).index(methods_start):]:
            use = [r for r in group if r[method] is not None]
            if not use:
                yield dict(**key, method=method, n=0, missed=len(group))
                continue
            errors = [max(0., r[method])-r['truth'] for r in use]
            raw = [r[method]-r['truth'] for r in use]
            high = [r for r in use if r['truth'] >= r.get('midpoint', 10.)]
            low = [r for r in use if r['truth'] < r.get('midpoint', 10.)]
            yield dict(**key, method=method, n=len(use), missed=len(group)-len(use),
                       mae=mean(map(abs, errors)), worst=max(map(abs, errors)),
                       signed_bias=mean(raw), raw_mae=mean(map(abs, raw)),
                       low=len(low), high=len(high),
                       fp=sum(r[method] >= r.get('midpoint', 10.) for r in low),
                       fn=sum(r[method] < r.get('midpoint', 10.) for r in high))


def table(rows):
    stream = io.StringIO()
    writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator='\n')
    writer.writeheader()
    for row in rows:
        writer.writerow({k: format(x, '.7f') if isinstance(x, float) else x
                         for k, x in row.items()})
    return stream.getvalue()


def report():
    pairs, refs = [], []
    for name, records in {**dynamic(), **constant()}.items():
        pairs.extend(paired(records, name))
        if name in ('3', 'full', 'CC811', 'CC523'):
            refs.extend(reference(records, name))
    return {'pairs': table(pairs), 'reference': table(refs),
            'scores': table(list(score(pairs, ('series', 'd'), 'pair'))),
            'reference_scores': table(list(score(refs, ('series', 'kind'), 'recent')))}


def run(outputs):
    p = argparse.ArgumentParser()
    p.add_argument('--write', action='store_true')
    args = p.parse_args()
    for stem, data in outputs.items():
        path = HERE / (stem + '.csv')
        if args.write:
            path.write_text(data)
        elif path.read_text() != data:
            raise ValueError('output mismatch ' + stem)


if __name__ == '__main__':
    run(report())
