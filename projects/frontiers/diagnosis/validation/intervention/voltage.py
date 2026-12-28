"""Candidate passive readout. Accepts only an already isolated discharge."""
from bisect import bisect_left, bisect_right
from math import isfinite
from typing import NamedTuple


class Event(NamedTuple):
    hour: float
    ready: float  # conservative elapsed seconds including the 150 s search
    vh: float


def stops(t, v):
    """Locate protocol events by voltage edges. Return pre-step indices and availability."""
    if len(t) != len(v) or len(t) < 2:
        raise ValueError('incomplete voltage record')
    if (not all(isfinite(a) and isfinite(b) and b > 0 for a, b in zip(t, v))
            or any(a > b for a, b in zip(t, t[1:]))):
        raise ValueError('bad clock or voltage')
    delta = [a-b for a, b in zip(v, v[1:])]
    accepted = []
    previous = -float("inf")
    for k, drop in enumerate(delta):
        start = t[k+1]
        if drop < .1-1e-10 or start < previous + 250.:
            continue
        if start+150 >= t[-1]:
            break
        def edges(left, right):
            return range(bisect_left(t, start+left)-1, bisect_right(t, start+right)-1)
        if not any(delta[j] <= -.1+1e-10 for j in edges(25, 38)):
            continue
        j = max(edges(120, 150), key=delta.__getitem__, default=None)
        if j is not None and delta[j] >= .01-1e-10:
            previous = start
            accepted.append((j, t[bisect_right(t, start+150)]))
    return accepted


def indices(t, v, level=3.5):
    anchors = stops(t, v)
    for k, (j, ready) in enumerate(anchors):
        if v[j] > level:
            continue
        if not k:
            return None
        i = anchors[k-1][0]
        f = (v[i]-level)/(v[i]-v[j])
        return i, j, f, ready
    return None


def marker(seconds, volts, level=3.5):
    """First pulse-marker crossing. Returned integral is the optional voltage control."""
    t, v = list(seconds), list(volts)
    where = indices(t, v, level)
    if where:
        i, j, f, ready = where
        def area(a, b):
            return sum((v[s]+v[s+1])*(t[s+1]-t[s]) for s in range(a, b))/7200
        return Event((t[i]-t[0]+f*(t[j]-t[i])) / 3600,
                     ready-t[0], area(0, i)+f*area(i, j))
    return None


def readout(reference_h, observed_h, current_ma, volts=3.7):
    if not all(isfinite(x) and x > 0 for x in (reference_h, observed_h, current_ma, volts)):
        raise ValueError('nonpositive time, calibrated current or voltage')
    return (reference_h/observed_h-1)*current_ma/volts


def interval(reference_h, observed_h, current_ma, error):
    """Nonnegative mS compatible with an assumed multiplicative time-ratio budget."""
    if not 0 <= error < 1:
        raise ValueError('error must be in [0,1)')
    readout(reference_h, observed_h, current_ma)
    k = current_ma/3.7
    ratio = reference_h/observed_h
    lower = k*(ratio/(1+error)-1)
    upper = k*(ratio/(1-error)-1)
    if upper < 0:
        return None
    return max(0., lower), upper


def compare_csv(ordinary, candidate, current_ma, error):
    """Read two finite CSV records, never sending commands or changing files."""
    import csv
    def load(path):
        with path.open() as f:
            records = csv.DictReader(f)
            if records.fieldnames != ['seconds', 'volts']:
                raise ValueError('expected header seconds,volts')
            values = [(float(r['seconds']), float(r['volts'])) for r in records]
        if not values:
            raise ValueError('empty record')
        return marker(*zip(*values))
    a, b = load(ordinary), load(candidate)
    if a is None or b is None:
        return dict(status='missing marker')
    limits = interval(a.hour, b.hour, current_ma, error)
    return dict(status='conditional' if limits is not None else 'model conflict',
                ordinary_h=a.hour, observed_h=b.hour, available_s=b.ready,
                signed_mS=readout(a.hour, b.hour, current_ma),
                error=error, compatible_mS=limits)


if __name__ == '__main__':
    import argparse
    import json
    from pathlib import Path
    p = argparse.ArgumentParser(description='Offline comparison of segmented DST records')
    p.add_argument('ordinary', type=Path)
    p.add_argument('candidate', type=Path)
    p.add_argument('--ma', required=True, type=float, help='profile mean current in mA')
    p.add_argument('--error', required=True, type=float, help='assumed relative ratio error')
    a = p.parse_args()
    print(json.dumps(compare_csv(a.ordinary, a.candidate, a.ma, a.error), indent=2))
