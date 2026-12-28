"""F16 challenge. Fixed-window estimates and joint conductance intervals.

The input columns D1..3, J1..3, H1..3 are cumulative. The three-window
calculation uses *increments* between successive anchors. No estimation
function receives an evaluation label, file name or cell number.
"""
from dataclasses import dataclass
from math import inf, fsum, sqrt
from statistics import median, mean
from itertools import combinations
from pathlib import Path
import csv
import io
import argparse

HERE = Path(__file__).resolve().parent


@dataclass(frozen=True)
class Trace:
    d: tuple
    j: tuple
    h: tuple
    seen: tuple


def measurements(r, hold=0):
    def seq(key):
        return tuple(float(r[key + str(i)]) for i in (1, 2, 3) if r[key + str(i)] != '')
    d = tuple(x + hold * z for x, z in zip(seq('D'), seq('right_delta')))
    t = Trace(d, seq('J'), seq('H'), seq('seen_s'))
    if any(min(diff(seq_)) <= 0 for seq_ in (d, t.j, t.h)):
        raise ValueError('Expected positive window charge, exposure and duration')
    return t


def diff(values):
    return tuple(x - y for x, y in zip(values, (0.,) + tuple(values)))


def dot(a, b):
    return fsum(x*y for x, y in zip(a, b, strict=True))


def regression(rows, y):
    """Small full-rank least squares via modified Gram-Schmidt."""
    orth = []
    triangular = []
    for col in zip(*rows, strict=True):
        r = []
        for q in orth:
            r.append(dot(q, col))
            col = [x - r[-1]*u for x, u in zip(col, q)]
        r.append(sqrt(dot(col, col)))
        if r[-1] < 1.e-10:
            raise ValueError('Design matrix rank')
        orth.append([v/r[-1] for v in col])
        triangular.append(r)
    solution = [0.] * len(orth)
    for j in reversed(range(len(orth))):
        residual = dot(orth[j], y) - fsum(
            solution[k] * triangular[k][j] for k in range(j+1, len(orth)))
        solution[j] = residual / triangular[j][j]
    return tuple(solution)


def contrasts(trace, weights, fixed=False):
    """Pairs (a,b) imposing |a+b*g| <= e. k>=0 automatic since D,J>0."""
    points = [(d/q, j/q) for d, j, q in zip(diff(trace.d), diff(trace.j), weights)]
    if fixed:
        return [(a-1., b) for a, b in points]
    return [((a-c)/2, (b-d)/2) for (a, b), (c, d) in combinations(points, 2)]


def error(lines, g):
    return max(abs(a + b*g) for a, b in lines)


def interval(lines, e):
    """Return inclusive lower and upper bounds. Reversed means infeasible."""
    low, high = 0., inf
    for a, b in lines:
        if b < 0:
            a, b = -a, -b
        if b == 0:
            if abs(a) > e:
                return inf, -inf
            continue
        low = max(low, (-e-a)/b)
        high = min(high, (e-a)/b)
    return low, high


def minimax(lines):
    """Bisection in tolerance with g=0 providing a finite starting bound."""
    low, high = 0., error(lines, 0.)
    for _ in range(48):
        middle = (low + high) / 2
        a, b = interval(lines, middle)
        if a <= b:
            high = middle
        else:
            low = middle
    a, b = interval(lines, high)
    if b == inf:
        raise ValueError('No conductance contrast')
    return (a + b) / 2, high


def local(trace, ref):
    return tuple((q-d)/j for q, d, j in zip(ref, diff(trace.d), diff(trace.j)))


def calibrate(training):
    traces = [t for t, g in training]
    y = [g for t, g in training]
    ordinary = [t for t, g in training if g == 0]

    def medians(sequences):
        return tuple(map(median, zip(*sequences)))
    ref = medians([diff(t.d) for t in ordinary])
    # Direct cumulative controls use the median total, not the sum of medians.
    q = medians([t.d for t in ordinary])
    hours = medians([t.h for t in ordinary])
    simple = []
    effective = []
    multi = []
    for k in range(3):
        z = [q[k] - t.d[k] for t in traces]
        losses = [v/t.h[k] for v, t in zip(z, traces)]
        effective.append(dot(losses, losses)/dot(losses, y))
        simple.append(regression([(1., v/t.j[k]) for v, t in zip(z, traces)], y))
        multi.append(regression([(1., *local(t, ref)[:k+1]) for t in traces], y))
    tol = [max(error(contrasts(t, ref, fixed), g) for t, g in training)
           for fixed in (False, True)]
    return dict(ref=ref, q=q, hours=hours, constant=median(y), effective=effective,
                simple=simple, multi=multi, tol=tol)


def individual(trace, fit, k):
    d, j, h = trace.d[k], trace.j[k], trace.h[k]
    deficit = fit['q'][k] - d
    g = deficit / j
    profile = local(trace, fit['ref'])
    values = dict(constant=fit['constant'],
                  exposure=g, constant_V=deficit/(3.7*h),
                  fitted_V=deficit/(fit['effective'][k]*h),
                  duration=(fit['hours'][k]-h)*(d/h)/(3.7*h),
                  linear=dot(fit['simple'][k], (1., g)),
                  windows=dot(fit['multi'][k], (1., *profile[:k+1])),
                  local_window=profile[k])
    return {key: max(0., x) for key, x in values.items()}


def point(traces, fit, k):
    observations = [individual(t, fit, k) for t in traces]
    return {key: median([obs[key] for obs in observations])
            for key in observations[0]}


def crossing(curve, threshold):
    return next((i for i, x in enumerate(curve, 1) if 0 <= x < threshold), '')


def bounds(traces, fit, fixed, label):
    lines = [pair for t in traces for pair in contrasts(t, fit['ref'], fixed)]
    prediction, minimum = minimax(lines)
    tol = fit['tol'][int(fixed)]
    a, b = interval(lines, tol)
    lower, upper = interval(lines, .01)
    return dict(g=prediction, min_e=minimum, true_e=error(lines, label), cal_e=tol,
                g_low=a, g_high=b, low_at_1pct=lower, high_at_1pct=upper,
                zero_e=error(lines, 0), ten_e=error(lines, 10),
                indistinguishable_e=5 * max(abs(y) for x, y in lines))


def read(name):
    with (HERE / (name + '.csv')).open() as f:
        return list(csv.DictReader(f))


def label(r):
    return 1000./float(r['ohms']) if r['ohms'] else 0.


def prefixes(rows):
    for n in (1, 5, 20, 100):
        yield str(n), rows[:n]
    yield 'all', rows
    yield 'last20', rows[-20:]


def status(records, fit, fixed):
    """One-step intervals intersected in column order. Missing marker abstains."""
    e = fit['tol'][int(fixed)]
    lower, upper = 0., inf
    first_low = first_high = first_wrong = failed = ''
    truth = label(records[0])
    for k, r in enumerate(records, 1):
        if not r['D3']:
            continue
        lo, hi = interval(contrasts(measurements(r), fit['ref'], fixed), e)
        lower = max(lower, lo)
        upper = min(upper, hi)
        if not first_wrong and not lower <= truth <= upper:
            first_wrong = k
        if lower > upper:
            failed = k
            break
        if lower > 10 and not first_high:
            first_high = k
        if upper < 10 and not first_low:
            first_low = k
    return dict(first_low=first_low, first_high=first_high, label_excluded=first_wrong,
                model_failure=failed)


def analyze():
    training = read('training')
    life = read('life')
    coeffs, inventory, limits, results, timing, holds = [], [], [], [], [], []
    fits = {hold: calibrate([(measurements(r, hold), label(r)) for r in training])
            for hold in [0, -1, 1]}
    fit = fits[0]
    for k in range(3):
        w = fit['multi'][k] + ('',) * (2-k)
        coeffs.append(dict(marker=k+1, Q_inc=fit['ref'][k], Q_cum=fit['q'][k],
                           H=fit['hours'][k], V_eff=fit['effective'][k],
                           alpha=fit['simple'][k][0], beta=fit['simple'][k][1],
                           intercept=w[0], first=w[1], second=w[2], third=w[3]))
    progress = []
    for cell in range(58, 71):
        records = [r for r in life if int(r['cell']) == cell]
        if ([int(r['cycle']) for r in records] != list(range(1, len(records)+1))
                or len({label(r) for r in records}) != 1 or len(records) < 100):
            raise ValueError('History integrity')
        g = label(records[0])
        base = dict(cell=cell, pilot=int(cell == 66), truth=g)
        for fixed, method in [(False, 'free'), (True, 'fixed')]:
            progress.append(dict(**base, method=method, **status(records, fit, fixed)))
        for method in ('terminal', 'inventory', 'nominal'):
            u = [float(r[method]) for r in records]
            inventory.append(dict(**base, method=method, bound=min(u),
                                  witness=u.index(min(u))+1, below10=crossing(u, 10),
                                  below50=crossing(u, 50), below100=crossing(u, 100)))
        for k in range(3):
            available = [r for r in records if r['D'+str(k+1)]]
            seen = [measurements(r).seen[k] for r in available]
            timing.append(dict(**base, marker=k+1, valid=len(seen), first_s=seen[0],
                               median_s=median(seen), min_s=min(seen), max_s=max(seen),
                               to20_observed_h=(fsum(float(r['seconds'])
                                                     for r in records[:19])+seen[19])/3600,
                               median_lead_s=median([float(r['seconds'])-v
                                                    for r, v in zip(available, seen)])))
        for prefix, subset in prefixes(records):
            block = [measurements(r) for r in subset]
            traces = [t for t in block if len(t.d) == 3]
            extra = {}
            for fixed, method in ([(False, 'free'), (True, 'fixed')] if traces else []):
                b = bounds(traces, fit, fixed, g)
                limits.append(dict(**base, prefix=prefix, valid=len(traces), model=method, **b))
                extra[method] = b['g']
            for k in range(3):
                selected = [t for t in block if len(t.d) > k]
                if not selected:
                    continue
                values = point(selected, fit, k)
                if k == 2:
                    values.update(extra)
                for method, estimate in values.items():
                    results.append(dict(**base, prefix=prefix, marker=k+1,
                                        valid=len(selected), method=method, prediction=estimate,
                                        absolute_error=abs(estimate-g)))
            if traces and prefix in ('20', 'all', 'last20'):
                for hold in (-1, 0, 1):
                    observations = [measurements(r, hold) for r in subset if r['D3']]
                    cal = fits[hold]
                    score = point(observations, cal, 2)
                    b = bounds(observations, cal, False, g)
                    holds.append(dict(**base, prefix=prefix, hold=hold,
                                      exposure=score['exposure'], linear=score['linear'],
                                      windows=score['windows'], free=b['g'],
                                      true_e=b['true_e'], cal_e=b['cal_e']))
    summary = {}
    for r in results:
        if not r['pilot']:
            key = r['prefix'], r['marker'], r['method']
            summary.setdefault(key, []).append(r)
    scores = []
    for (prefix, marker, method), group in summary.items():
        if len(group) != (11 if prefix == 'last20' and marker == 3 else 12):
            raise ValueError('Incomplete transfer group')
        errors = [r['absolute_error'] for r in group]
        positives = [r for r in group if r['prediction'] >= 10]
        scores.append(dict(prefix=prefix, marker=marker, method=method, cells=len(group),
                           mae=mean(errors), worst=max(errors),
                           true_positive=sum(r['truth'] >= 10 for r in positives),
                           false_positive=sum(r['truth'] < 10 for r in positives)))
    return dict(calibration=coeffs, inventory=inventory, intervals=limits,
                predictions=results, scores=scores, timing=timing, sensitivity=holds,
                progress=progress)


def verify(write=False):
    for name, rows in analyze().items():
        def fmt(v):
            return f'{v:.9f}' if isinstance(v, float) else str(v)
        stream = io.StringIO()
        writer = csv.writer(stream, lineterminator='\n')
        writer.writerow(rows[0].keys())
        for r in rows:
            writer.writerow([fmt(x) for x in r.values()])
        path = HERE / (name + '.csv')
        if write:
            path.write_text(stream.getvalue())
        elif path.read_text() != stream.getvalue():
            raise ValueError('Mismatch ' + name)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    verify(parser.parse_args().write)
