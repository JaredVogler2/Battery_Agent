"""First-stop diagnostics for two independent lithium-sulfur studies.

Exact rational arithmetic on rounded marker estimates. Hours, Ah and A for
Zhang. Hours, percentage points and points/hour for Maurer.
"""
import csv
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction as R
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
FAST = R('3.4')
SLOW = FAST / 5


def rows(name):
    with (HERE / name).open() as f:
        return list(csv.DictReader(f))


@dataclass(frozen=True)
class Trial:
    h: R
    rate: R
    q: R

    @property
    def stop(self):
        return self.h + self.q / self.rate

    def virtual(self, rate=FAST):
        """Start a faster trial that must hit the same quantity at the same time."""
        if rate < self.rate:
            raise ValueError('The reverse direction does not preserve first stops')
        return self.stop - self.q / rate, self.q


def zhang(arm='experiment', by_difference=True):
    res = []
    for a in rows('zhang.csv'):
        if a['arm'] == arm and a['first_C'] == '1':
            capacity = a['second_marker_Ah']
            if by_difference and a['second_by_difference_Ah']:
                capacity = a['second_by_difference_Ah']
            res.append(Trial(R(a['rest_min']) / 60, R(a['second_C']) * FAST, R(capacity)))
    return sorted(res, key=lambda t: t.h)


def maurer():
    res = defaultdict(list)
    for a in rows('maurer.csv'):
        key = int(a['DOD_pct']), R(a['C'])
        res[key].append((R(a['rest_min']) / 60, R(a['gain_points'])))
    return res


def slopes(knots):
    return [(b-a)/(t-s) for (s, a), (t, b) in zip(knots, knots[1:])]


def value(knots, t):
    """Linearly interpolate with constant continuation past both ends."""
    for (s, a), (u, b) in zip(knots, knots[1:]):
        if t <= u:
            return a + (b-a) * max(0, t-s) / (u-s)
    return knots[-1][1]


def first_stop(knots, trial):
    """Exact prefix test on a piecewise linear curve."""
    if value(knots, trial.stop) != trial.q:
        return False
    times = [trial.h] + [s for s, _ in knots if trial.h < s < trial.stop]
    return all(value(knots, t) > (t-trial.h)*trial.rate for t in times if t < trial.stop)


def majorant(points):
    """Least nondecreasing concave majorant of sorted observations."""
    hull = []
    for h, q in points:
        if hull:
            if h <= hull[-1][0]:
                raise ValueError('Require strictly ordered starts')
            q = max(hull[-1][1], q)
        hull.append((h, q))
        while len(hull) >= 3:
            a, b = slopes(hull[-3:])
            if a > b:
                break
            del hull[-2]
    return hull


def errors(points):
    """Sharp symmetric vertical errors for a monotone or concave response."""
    drop, i, j = max((a-b, t, s) for (t, a), (s, b) in combinations(points, 2))
    e_mon = max(R(0), drop / 2)
    hull = majorant(points)
    e_con = max(value(hull, t)-q for t, q in points)/2
    return e_mon, e_con, i if drop > 0 else None, j if drop > 0 else None


def rise_fall(points, rate):
    """Smallest rise and decline limits for exact constant-rate data."""
    k = slopes(points)
    if min(k) <= -rate:
        raise ValueError('Two ordered starts would have unordered first stops')
    real = [v / (1 + v / rate) for v in k]
    return max(R(0), max(real)), max(R(0), -min(real))


@dataclass(frozen=True)
class Tail:
    a: R
    b: R
    h: R
    q: R
    k: R

    def upper(self, h):
        return self.q + (h - self.h) * self.k

    def slow_limit(self, difference, slow_h):
        """Under common inventory, solve the moving end-time inequality for y."""
        if self.k * difference >= 1:
            return None
        return self.upper(slow_h) / (1 - self.k * difference)


def tails(fast, e=R(0), jitter=R(0)):
    """All pairwise extrapolation ceilings for the concave fast branch."""
    for a, b in combinations(fast, 2):
        distance = b.h - a.h - 2 * jitter
        if distance <= 0:
            continue
        k = (b.q + e - max(0, a.q - e)) / distance
        if k < 0:
            raise ValueError('No nondecreasing trajectory for these separated starts')
        yield Tail(a.h, b.h, b.h - jitter, b.q + e, k)


def predict(prefix, target, e=R(0)):
    """One-sided rest-ordered prediction, fast training and a fast or slow holdout."""
    diff = 1/target.rate - 1/FAST
    options = ((a.slow_limit(diff, target.h), a.a, a.b) for a in tails(prefix, e))
    return min(v for v in options if v[0] is not None)


def diagnosis(data, e=R(0), jitter=R(0), rel=R(0), slow_error=None):
    """Conservative pair bounds. Calibration is shared within each current.

    H0 assumes one inventory. H1 assumes concave fast inventory and permits
    a nonnegative penalty at faster readout. The outputs are deterministic
    conditional bounds, never sampling intervals.
    """
    fast, slow = data[:-1], data[-1]
    if not (0 <= e < min(t.q for t in data) and 0 <= jitter < fast[0].h
            and 0 <= rel < 1 and all(t.rate == FAST for t in fast) and slow.rate == SLOW):
        raise ValueError('Unsupported design or uncertainty')
    r, s = FAST * (1 + rel), SLOW * (1 - rel)
    d = 1/s - 1/r
    if slow_error is None:
        slow_error = e
    if not 0 <= slow_error < slow.q:
        raise ValueError("Slow reading must be positive")
    c = slow.q - slow_error
    hs = slow.h + jitter
    when = hs + c * d + jitter
    pairs = list(tails(fast, e, jitter))
    # The fast secant at actual stop times has slope k/(1+k/r).
    # Retain only bounds increasing with the true slow reading.
    valid = [p for p in pairs if p.k*d < 1]
    if not valid:
        raise ValueError('No informative late pair')
    cap, i, j = min((p.slow_limit(d, hs), p.a, p.b) for p in valid)
    gap = max(R(0), max((c - p.upper(hs + c*d))/(1 + p.k/r) for p in valid))
    ceiling = min(p.upper(when + jitter) for p in pairs)
    return dict(a_min=i*60, b_min=j*60, slow_floor_Ah=c, common_concave_upper_Ah=cap,
                inconsistent=c > cap, gap_floor_Ah=gap, K_floor_Ah_per_A=gap/(r-s),
                fast_start_min=when*60, common_fast_min_Ah=c, flat_tail_fast_max_Ah=ceiling,
                common_report_min_Ah=c-e, flat_tail_report_max_Ah=ceiling+e,
                separation_Ah=c-ceiling-2*e)


def repaired(data, e):
    """Construct a common concave trajectory from noisy virtual observations."""
    lower = [(R(0), R(0))]
    for x in data:
        lower.append(Trial(x.h, x.rate, x.q-e).virtual())
    hull = majorant(lower)
    fast = [Trial(x.h, x.rate, value(hull, x.h)) for x in data[:-1]]
    s = data[-1]
    trials = fast + [Trial(s.h, s.rate, s.q-e)]
    knots = [(h+q/FAST, q) for h, q in hull]
    fits = all(abs(x.q-y.q) <= e and first_stop(knots, y) for x, y in zip(data, trials))
    return fits, trials, knots


def critical(data):
    """Bracket the exact symmetric error threshold to one microampere-hour."""
    low, high = 0, 100000
    while high-low > 1:
        mid = (low+high)//2
        if diagnosis(data, R(mid, 1000000))['inconsistent']:
            low = mid
        else:
            high = mid
    low, high = R(low, 1000000), R(high, 1000000)
    if not (diagnosis(data, low)['inconsistent'] and repaired(data, high)[0]):
        raise ValueError('Bracket lacks a matching necessity and sufficiency certificate')
    return low, high


def witnesses(data):
    """Alternative paths consistent with the data (or the stated repair)."""
    base = [(R(0), R(0))] + [(x.stop, x.q) for x in data]
    gap = diagnosis(data)['gap_floor_Ah']
    fast = base[:-1] + [(data[-1].stop, data[-1].q-gap)]
    slow = [(s, y+gap) for s, y in fast]
    yield 'common_reacceleration', data, base, base
    yield 'concave_rate_penalty', data, fast, slow
    _, high = critical(data)
    _, noisy, shape = repaired(data, high)
    yield 'concave_common_repaired', noisy, shape, shape


def acceleration(data, e, slow_error, factor):
    """Relax concavity to a single multiplier on the last fast stop secant.

    Exact clocks and rates. The question is whether the average rise from
    the last fast stop to the slow stop may exceed the previous average.
    """
    x, y, z = data[-3:]
    a, b, c = x.q-e, y.q+e, z.q-slow_error
    pa = x.h + a/FAST
    pb = y.h + b/FAST
    pc = z.h + c/SLOW
    k = (b-a)/(pb-pa)
    if not (a < b < c and pa < pb < pc and factor >= 0):
        raise ValueError('Need ordered tail endpoints')
    # For b in the stated interval, ratio (c-b)/(pc-pb) increases
    # with c and decreases with b in this design.
    if y.rate != FAST or x.rate != FAST or z.rate != SLOW or z.h <= y.h:
        raise ValueError('Rate order differs from studied design')
    return dict(fast_error_mAh=1000*e, slow_error_mAh=1000*slow_error,
                preceding_max_A=k, common_late_min_A=(c-b)/(pc-pb),
                common_ratio_min=(c-b)/(pc-pb)/k, allowed_factor=factor,
                gap_floor_Ah=max(R(0), (c-b)-factor*k*(pc-pb)))


def outputs():
    fit, forecast, stresses, paths, repair, ma = [], [], [], [], [], []
    for arm in ('experiment', 'simulation'):
        data = zhang(arm)
        for x in data:
            fit.append(dict(arm=arm, start_min=x.h*60, current_A=x.rate, second_Ah=x.q,
                            stop_min=x.stop*60, equivalent_1C_start_min=x.virtual()[0]*60))
        for j in range(2, len(data)):
            x = data[j]
            limit, a, b = predict(data[:j], x)
            forecast.append(dict(arm=arm, start_min=x.h*60, current_A=x.rate,
                                 a_min=a*60, b_min=b*60, monotone_min_Ah=data[j-1].q,
                                 common_concave_max_Ah=limit, actual_Ah=x.q,
                                 excess_Ah=max(R(0), x.q-limit)))
        for by_diff in (True, False):
            arr = zhang(arm, by_diff)
            for e in ([0, 5, 10, 20, 30, 40, 45, 50, 55, 60] if arm == 'experiment' else [0, 20]):
                for dt, rel in ((0, 0), (1, 1)):
                    res = diagnosis(arr, R(e, 1000), R(dt, 60), R(rel, 100))
                    stresses.append(dict(arm=arm, slow_source='difference' if by_diff else 'triangle',
                                         error_mAh=e, slow_error_mAh=e, jitter_min=dt, shared_current_pct=rel, **res))
    exp = zhang()
    for e1, e2 in [(5, 110), (10, 60), (20, 110)]:
        res = diagnosis(exp, R(e1, 1000), slow_error=R(e2, 1000))
        stresses.append(dict(arm='experiment', slow_source='difference', error_mAh=e1,
                             slow_error_mAh=e2, jitter_min=0, shared_current_pct=0, **res))
    accel = [acceleration(exp, R(f, 1000), R(s, 1000), mult)
             for f, s in [(0, 0), (5, 110), (10, 10), (20, 20), (40, 40)]
             for mult in (1, 2, 3, 5, 10, 20)]
    for name, trials, fast, slow in witnesses(exp):
        for (t, a), (u, b) in zip(fast, slow, strict=True):
            assert t == u
            paths.append(dict(path=name, elapsed_min=t*60, fast_Ah=a, slow_Ah=b))
        for x, y in zip(exp, trials):
            assert first_stop(fast if y.rate == FAST else slow, y)
            repair.append(dict(path=name, start_min=x.h*60, current_A=x.rate,
                               second_Ah=x.q, witness_Ah=y.q, correction_mAh=1000*(y.q-x.q)))
    for (dod, rate), points in maurer().items():
        for omit in ((False, True) if dod == 100 else (False,)):
            series = points[1:] if omit else points
            em, ec, a, b = errors(series)
            up, down = rise_fall(series, rate*100)
            ma.append(dict(DOD_pct=dod, C=rate, first_min=series[0][0]*60, n=len(series),
                           monotone_error_pp=em, concave_error_pp=ec,
                           worst_earlier_min=a*60 if a is not None else '',
                           worst_later_min=b*60 if b is not None else '',
                           decline_pp=em*2, decline_after_0p30_each_pp=max(R(0), 2*em-R('0.6')),
                           rise_min_pp_h=up, decline_min_pp_h=down))
    return dict(stops=fit, predictions=forecast, sensitivity=stresses, paths=paths,
                readouts=repair, groups=ma, acceleration=accel)


def generate(outdir):
    for filename, data in outputs().items():
        with (Path(outdir) / (filename + '.csv')).open('w', newline='') as f:
            w = csv.DictWriter(f, fieldnames=list(data[0]), lineterminator='\n')
            w.writeheader()
            for row in data:
                w.writerow({k: f'{float(v):.7f}' if isinstance(v, R) else v
                            for k, v in row.items()})


if __name__ == '__main__':
    generate(HERE)
