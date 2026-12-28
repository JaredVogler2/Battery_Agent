"""F20 empirical controls. Offline analysis of extracted positions, no cell control."""
import argparse
import csv
from dataclasses import dataclass
import io
from itertools import product
from math import inf
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
LAN = (0.1, 0.2, 0.25, 0.5, 0.6, 1, 0.1)
YANG = (0.5, 1, 2, 4, 2, 1)
ZHANG = (0.1, 0.2, 0.3, 0.5, 0.7, 1)
# coordinate, zero tick, upper tick, upper value (mAh/g), point and tick
# stress radii (pixels). Coordinates refer to the intrinsic PDF raster.
Y5 = ('y_px', 409, 87, 120, 5, 1.5)
Z6 = ('y_px', 951.5, 35.5, 180, 12, 2)
SCALE = {
    'L4b': ('y_px', 494, 103, 150, 8, 1.5),
    'L5e': ('x_px', 1517, 1902.5, 150, 3, 1.5),
    'Y5b_gel': Y5, 'Y5b_base': Y5,
    'Y6c': ('y_px', 306, 50.5, 200, 4, 1.5),
    'Z6a_60': Z6, 'Z6a_80': Z6,
    'Z5a_80': ('x_px', 144.5, 1204.5, 160, 8, 2),
}


@dataclass(frozen=True)
class Band:
    value: float
    lo: float
    hi: float

    def __post_init__(self):
        if not self.lo <= self.value <= self.hi:
            raise ValueError('unordered interval')


def corners(fn, *bands):
    """For functions separately monotone in each variable, even if direction changes."""
    vals = [fn(*point) for point in product(*[(b.lo, b.hi) for b in bands])]
    return Band(fn(*(b.value for b in bands)), min(vals), max(vals))


def capacity(row):
    name, zero, high, value, dp, dt = SCALE[row['panel']]
    x = float(row[name])
    return corners(lambda p, a, b: value * (p - a) / (b - a),
                   Band(x, x - dp, x + dp), Band(zero, zero - dt, zero + dt),
                   Band(high, high - dt, high + dt))


def groups():
    by_group = {}
    with (HERE / 'readings.csv').open() as src:
        for row in csv.DictReader(src):
            key = (row['panel'], row['group'], row['rate_C'])
            by_group.setdefault(key, []).append(capacity(row))
    for (panel, group, rate), v in by_group.items():
        yield dict(panel=panel, group=group, rate_C=rate, n=len(v),
                   q=median(z.value for z in v), lo=median(z.lo for z in v),
                   hi=median(z.hi for z in v), min_lo=min(z.lo for z in v),
                   max_hi=max(z.hi for z in v))


def table():
    return {(r['panel'], r['group']): Band(r['q'], r['lo'], r['hi']) for r in groups()}


def block_tests(data):
    # Return blocks allow unknown monotone baseline drift in either direction.
    # Unbracketed comparisons are descriptive only.
    checks = [('L4b', 4, 6, None), ('L4b', 1, 6, 7),
              ('Y5b_gel', 1, 2, None), ('Y5b_base', 1, 2, None)]
    for panel in ('Y5b_gel', 'Y5b_base'):
        checks.extend([(panel, 2, 3, 6), (panel, 2, 5, 6), (panel, 3, 4, 5)])
    for panel, first, middle, last in checks:
        start = data[panel, str(first)]
        end = start if last is None else data[panel, str(last)]
        lower = min(start.lo, end.lo)
        upper = max(start.hi, end.hi)
        test = data[panel, str(middle)]
        yield dict(panel=panel, start=first, test=middle, end=last or '',
                   min_gap_mAh_g=lower - test.hi, max_gap_mAh_g=upper - test.lo,
                   min_gap_pct=100 * (1 - test.hi / lower),
                   max_gap_pct=100 * (1 - test.lo / upper))


def factorial(data, alternative='Z6a_80'):
    """Values at T=60 and T=80, ordered slow60, slow80, fast60, fast80."""
    slow, fast = ('4', '6') if alternative == 'Z6a_80' else ('1', '2')
    return (data['Z6a_60', '4'], data[alternative, slow],
            data['Z6a_60', '6'], data[alternative, fast])


def effect(a, b, c, d):
    """a,c delivered at 60 degrees C. b,d are 80-degree rate references."""
    i, j = 75, 150  # mA/g at 0.5 C and 1 C, Zhang methods p. 7
    slow, fast = 100 * a / b, 100 * c / d
    rs, rf = 100 * i / b, 100 * j / d
    if not 0 < fast < slow <= 100 or not 0 < rs < rf or d-c <= b-a:
        raise ValueError('Data no longer satisfy the ordered rate and deficit assumptions')
    gap = slow - fast
    dt = a / i - c / j
    return dict(
        slow_pct=slow, fast_pct=fast, gap_pp=gap, slow_rate_pp_h=rs,
        fast_rate_pp_h=rf, slow_end_h=a/i, fast_end_h=c/j,
        apparent_min_speed_pp_h=gap/dt,
        gain_fit_min_error_mAh_g=(a*d-b*c)/(a+b+c+d),
        shift_fit_min_error_mAh_g=abs((d-c)-(b-a))/4,
        aligned_end_min_error_pp=gap/2,
        slow_demand_at_fast_stop_pct=70 - rs * (70 - fast) / rf,
    )


def comparisons(data):
    for ref in ('Z6a_80', 'Z5a_80'):
        inputs = factorial(data, ref)
        for field in effect(*(x.value for x in inputs)):
            result = corners(lambda *x: effect(*x)[field], *inputs)
            yield dict(warm_reference=ref, statistic=field, estimate=result.value,
                       lo=result.lo, hi=result.hi)


def clock_floor(slow, fast, rs, rf, cap=inf, target=70):
    """Infimum separations in hours. Strict where cap >= rs."""
    if not (0 < fast < target < slow and 0 < rs < rf and cap > 0):
        raise ValueError('Requires slow success and fast failure')
    gap = slow - fast
    extra = gap * max(0, 1 / cap - 1 / rs)
    threshold = (target - fast) * (1 / rs - 1 / rf) + extra
    return threshold, gap / rs + extra


def clocks(data):
    """Counterfactual replay conditional on time-independent test capacities."""
    for ref in ('Z6a_80', 'Z5a_80'):
        metrics = {row['statistic']: Band(row['estimate'], row['lo'], row['hi'])
                   for row in comparisons(data) if row['warm_reference'] == ref}
        u, v = metrics['slow_pct'], metrics['fast_pct']
        rs, rf = metrics['slow_rate_pp_h'], metrics['fast_rate_pp_h']
        gap = metrics['gap_pp']
        target = 70
        if not v.hi < target < u.lo or not rs.hi < rf.lo:
            raise ValueError('Unresolved ordering')
        for cap in (20, 25, 30, 40, 50, 75, 100, inf):
            te, ee = clock_floor(u.value, v.value, rs.value, rf.value, cap, target)
            # Conservative lower bounds across independent image stress intervals.
            stress_te = ((target - v.hi) * (1 / rs.hi - 1 / rf.lo)
                         + gap.lo * max(0, 1 / cap - 1 / rs.lo))
            stress_ee = gap.lo * max(1 / cap, 1 / rs.hi)
            yield dict(warm_reference=ref, speed_cap_pp_h=cap if cap < inf else 'none',
                       same_start_fits=int(cap >= metrics['apparent_min_speed_pp_h'].value),
                       strict_at_center=int(cap >= rs.value),
                       threshold_clock_floor_min=60 * te, stress_lower_min=60 * stress_te,
                       stop_clock_floor_min=60 * ee, stop_stress_lower_min=60 * stress_ee)


def serialize(rows):
    stream = io.StringIO()
    rows = list(rows)
    w = csv.DictWriter(stream, fieldnames=rows[0].keys(), lineterminator='\n')
    w.writeheader()
    for row in rows:
        w.writerow({k: f'{v:.6f}' if isinstance(v, float) else v for k, v in row.items()})
    return stream.getvalue()


def outputs():
    data = table()
    return {'groups.csv': serialize(groups()), 'contrasts.csv': serialize(block_tests(data)),
            'interaction.csv': serialize(comparisons(data)), 'clocks.csv': serialize(clocks(data))}


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--write', action='store_true')
    args = cli.parse_args()
    for filename, contents in outputs().items():
        if args.write:
            (HERE / filename).write_text(contents)
        elif (HERE / filename).read_text() != contents:
            raise SystemExit('Recompute ' + filename)
        print('OK', filename)
