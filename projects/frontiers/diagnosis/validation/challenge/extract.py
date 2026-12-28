"""Optional raw replay for the Cui sustained-load challenge, DOI 10.5281/zenodo.7703318.

Use the curated calibrations by default. Supply --training for the older
alternating data. --download accesses only pinned full-life CSV URLs.
"""
from pathlib import Path
from hashlib import sha1, sha256
import argparse
import csv
import io
import sys
from urllib.request import urlopen

import numpy as np

HERE = Path(__file__).resolve().parent


def area(times, values):
    """Cumulative trapezoids in hours."""
    step = np.diff(times) / 7200
    return np.r_[0., np.cumsum((values[1:] + values[:-1]) * step)]


def upper_limit(charge, exposure, cap):
    """Min (C + q[j] - q[i])/(J[j]-J[i]), J nondecreasing, from i < j.

    Bisection on maximum cumulative depletion. Positive cap, discharge has
    strictly positive total exposure. A zero-test failure is a model conflict.
    """
    def depletion(g):
        stock = charge - g * exposure
        return np.max(np.maximum.accumulate(stock) - stock)
    if depletion(0.) > cap:
        return -1.
    high = (cap + charge[-1]) / exposure[-1]
    if depletion(high) <= cap + 1.e-10:
        return high
    low = 0.
    for _ in range(38):
        mid = .5 * (low + high)
        if depletion(mid) > cap:
            high = mid
        else:
            low = mid
    return (low + high) * .5


def rest_indices(current):
    """One zero-current anchor before loading, one after each heavy pulse.

    An anchor is not available until the next observed transition.
    """
    starts = np.flatnonzero((np.abs(current[:-1]) < .05) & (current[1:] < -.4))
    heavy = np.flatnonzero((current[:-1] >= -4.) & (current[1:] < -4.)) + 1
    if len(starts) == 0 or len(heavy) == 0 or starts[0] >= heavy[0]:
        return []
    after = np.searchsorted(starts, heavy, side='right')
    after = after[after < len(starts)]
    return np.unique(np.r_[starts[0], starts[after]])


def landmarks(current, v):
    anchors = rest_indices(current)
    if not len(anchors):
        return []
    found = []
    for voltage in [3.9, 3.6, 3.5]:
        choices = np.flatnonzero(v[anchors] <= voltage)
        if not len(choices) or choices[0] == 0:
            break
        k = choices[0]
        a, b = anchors[k-1:k+1]
        frac = (v[a] - voltage) / (v[a] - v[b])
        found.append((a, b, frac))
    return found


def moving_marker(anchors, voltage, lower, upper, exposure, exposure_min):
    """Conservative bound using all intervening vertices and both endpoints."""
    if not len(anchors):
        return '', '', '', ''
    def first(level):
        candidates = np.flatnonzero(voltage[anchors] <= level)
        if not len(candidates) or candidates[0] == 0:
            return None
        i = candidates[0]
        a, b = anchors[i-1:i+1]
        return i - 1 + (voltage[a]-level)/(voltage[a]-voltage[b])
    left, right = first(3.503), first(3.497)
    if left is None or right is None:
        return '', '', '', ''
    grid = np.arange(len(anchors))
    points = np.r_[left, grid[(grid > left) & (grid < right)], right]
    def interpolate(seq):
        return np.interp(points, grid, seq[anchors])
    return (min(interpolate(lower)), max(interpolate(upper)),
            max(interpolate(exposure)), min(interpolate(exposure_min)))


def discharge(t, current, v):
    t = t - t[0]
    dt = np.diff(t)
    if (len(t) < 2 or not np.isfinite([t, current, v]).all()
            or dt.min() < 0 or t[-1] <= 0 or v.min() <= 0):
        raise ValueError('Malformed discharge')
    h = t / 3600
    q = 1000 * area(t, current)
    j = area(t, v)
    w = 1000 * area(t, abs(current))
    halfwidth = np.r_[0., np.cumsum(dt * abs(np.diff(current)) / 7.2)]
    qplus = q + .001 * w + 1.001 * halfwidth + h
    jminus = j - np.r_[0., np.cumsum(dt * abs(np.diff(v)) / 7200)] - .003 * h
    if np.any(np.diff(jminus) < -1.e-12) or jminus[-1] <= 0:
        raise ValueError('Voltage exposure must increase')
    holds = np.r_[0., np.cumsum(dt * np.diff(current) / 7.2)]
    result = dict(seconds=t[-1], rows=len(t), duplicate_times=int((dt == 0).sum()),
                  max_gap=dt.max(), delivered=-q[-1], J=j[-1], width=halfwidth[-1],
                  terminal=(3240 + qplus[-1]) / jminus[-1],
                  inventory=upper_limit(qplus, jminus, 3240),
                  nominal=upper_limit(qplus, jminus, 2700))
    markers = landmarks(current, v)
    for number in range(3):
        for name, series in [('D', -q), ('J', j), ('H', h), ('right_delta', -holds)]:
            value = ''
            if number < len(markers):
                a, b, frac = markers[number]
                value = series[a] + frac * (series[b] - series[a])
            result[name + str(number+1)] = value
        result['seen_s' + str(number+1)] = (
            t[markers[number][1] + 1] if number < len(markers) else '')
    d_min, d_max, j_max, j_min = moving_marker(
        rest_indices(current), v, -qplus, qplus-2*q, 2*j-jminus, jminus)
    result.update(D_min=d_min, D_max=d_max, J_max=j_max, J_min=j_min)
    return result


def pulse_counter(t, current, counter, v):
    """Retrospective counter check at finite rest, in calibration only.

    The counter column resets at sign changes. Summing the closing
    magnitudes of the signed active runs avoids subtracting across resets.
    """
    sign = np.sign(current)
    active = sign != 0
    starts = active & (sign != np.r_[0., sign[:-1]])
    ends = active & (sign != np.r_[sign[1:], 0.])
    inside = (sign[1:] == sign[:-1]) & active[1:]
    bad = int(np.count_nonzero(counter[starts])) + int((np.diff(counter)[inside] < 0).sum())
    counts = np.cumsum(np.where(ends, -sign * 1000 * counter, 0.))
    dt = np.diff(t)
    a, b, f = landmarks(current, v)[-1]
    def evaluate(x):
        return x[a] + f * (x[b] - x[a])
    width = np.r_[0., np.cumsum(dt * abs(np.diff(current)) / 7.2)]
    radius = evaluate(1.001*width + area(t, abs(current)) + (t-t[0])/3600)
    collapsed = []
    for keep in (np.r_[True, dt > 0], np.r_[dt > 0, True]):
        u, j = t[keep], current[keep]
        collapsed.append(np.sum(np.diff(u)*abs(np.diff(j))) / 7.2)
    return dict(run_issues=bad, pulse_D=evaluate(counts), radius=radius,
                width_first=collapsed[0], width_last=collapsed[1])


def calibration(folder):
    sys.path.insert(0, str(HERE.parent))
    import replay
    for r in replay.manifest():
        if r['group'] != 'DST811' or r['cell'] == '45':
            continue
        if r['exclude']:
            raise ValueError('Unexpected exclusion')
        c, d = replay.phases(r['file'], replay.read_bytes(folder, r))
        t, i, q, v = d
        cycle = 2 * [1000, 900, 800, 700, 600, 500, 400, 300, 200, 100, 50, 30, 20, 10].index(
            int(r['slot'])) + 1 + int(r['shunt'])
        yield dict(cell=int(r['cell']), cycle=cycle,
                   ohms=r['slot'] if int(r['shunt']) else '', **discharge(t, i, v),
                   **pulse_counter(t, i, q, v))


def content(r, folder, download=False):
    if download:
        with urlopen(r['url'], timeout=180) as f:
            raw = f.read()
    else:
        raw = (Path(folder) / r['file']).read_bytes()
    digest = sha1(f'blob {len(raw)}\0'.encode())
    digest.update(raw)
    if len(raw) != int(r['bytes']) or digest.hexdigest() != r['blob_sha1']:
        raise ValueError('Source mismatch ' + r['file'])
    return raw


def life(r, raw):
    import pandas as pd
    z = pd.read_csv(io.BytesIO(raw), header=None, dtype=float).values
    if z.shape[1] % 3:
        raise ValueError('Expected time, current and voltage triples')
    for k in range(0, z.shape[1], 3):
        block = z[:, k:k+3]
        padding = np.isnan(block).all(axis=1)
        n = int((~padding).sum())
        if n < 2 or padding[:n].any():
            raise ValueError('Empty or interrupted triplet')
        t, i, v = block[:n].T
        yield dict(cell=int(r['cell']), cycle=k//3+1, ohms=r['ohms'],
                   **discharge(t, i, v))


def render(rows):
    def fmt(x):
        return f'{x:.7f}' if isinstance(x, (float, np.floating)) else str(x)
    stream = io.StringIO()
    writer = csv.writer(stream, lineterminator='\n')
    writer.writerow(rows[0].keys())
    for row in rows:
        writer.writerow([fmt(x) for x in row.values()])
    return stream.getvalue()


def verify(name, rows, write=False):
    data = render(rows)
    path = HERE / (name + '.csv')
    if write:
        path.write_text(data)
    elif path.read_text() != data:
        raise ValueError('Mismatch ' + name)
    print(name, len(rows), 'rows checked', flush=True)


def verify_life(folder, download=False, write=False):
    rows, logs = [], []
    with (HERE / 'sources.csv').open() as f:
        for r in csv.DictReader(f):
            print(r['file'], flush=True)
            raw = content(r, folder, download)
            batch = list(life(r, raw))
            rows.extend(batch)
            logs.append(dict(cell=r['cell'], sha256=sha256(raw).hexdigest(), records=len(batch)))
            del raw
    verify('files', logs, write)
    verify('life', rows, write)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    group = p.add_mutually_exclusive_group()
    group.add_argument('--life', type=Path)
    group.add_argument('--download', action='store_true')
    p.add_argument('--training', type=Path)
    p.add_argument('--write', action='store_true')
    args = p.parse_args()
    if args.training:
        verify('training', list(calibration(args.training)), args.write)
    if args.life or args.download:
        verify_life(args.life, args.download, args.write)
    if not (args.life or args.training or args.download):
        p.error('Supply --life, --training or --download')
