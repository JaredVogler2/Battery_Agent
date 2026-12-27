"""C38. Compare spherical uptake for two volume histograms on a shared grid.

No source workbook is bundled. The public output contains only model results.
"""
import argparse
import csv
from fractions import Fraction
from hashlib import sha256
import io
from itertools import accumulate
import math
from pathlib import Path

import powder_curve as curve
import quantiles as q

SOURCE = '425f649f8aedf8b31b41b349989284c5884e36a7662838056ac4aa32be286f24'
OUTPUT = q.BASE / 'results/channel_order.csv'


def source(path):
    if sha256(path.read_bytes()).hexdigest() != SOURCE:
        raise ValueError('unexpected Li et al. source workbook')
    import openpyxl
    book = openpyxl.load_workbook(path, read_only=True, data_only=True)
    try:
        rows = list(book['Supplementary Fig. 17'].values)
    finally:
        book.close()
    headers = ('particle size/μm', 'volume fraction/%')
    if len(rows) != 102 or rows[1] != (*headers, None, *headers):
        raise ValueError('unexpected workbook layout')
    ds, a, _, other, b = zip(*rows[2:])
    if ds != other or any(r < 0 or not math.isfinite(r) for r in (*a, *b)):
        raise ValueError('mismatched grids or bad fractions')
    # Work in 0.005 percentage-point units for exact rounding and total checks.
    def counts(column):
        result = [Fraction(str(x))*200 for x in column]
        if any(x % 2 for x in result):
            raise ValueError('expected hundredths of a percent')
        return tuple(map(int, result))
    a, b = counts(a), counts(b)
    if (sum(a), sum(b)) != (20000, 20002):
        raise ValueError('unexpected column sums')
    return ds, a, b


def edges(ds):
    """Geometric midpoints, continuing local log spacing at exterior boundaries."""
    if len(ds) < 2 or not all(0 < a < b < math.inf for a, b in zip(ds, ds[1:])):
        raise ValueError('expected ordered positive diameters')
    inner = [math.sqrt(a*b) for a, b in zip(ds, ds[1:])]
    return [ds[0]**2/inner[0], *inner, ds[-1]**2/inner[-1]]


def extreme(counts, small, zeros_fixed, total=20000):
    """Maximize mass at small or large sizes under a half-unit rounding error."""
    lo = [max(0, v-1) for v in counts]
    hi = [v+1 if v or not zeros_fixed else 0 for v in counts]
    free = total-sum(lo)
    if free < 0 or total > sum(hi):
        raise ValueError('infeasible total')
    for i in sorted(range(len(lo)), reverse=not small):
        take = min(free, hi[i]-lo[i])
        lo[i] += take
        free -= take
    return lo


def normalized(counts):
    total = sum(counts)
    return [Fraction(x, total) for x in counts]


def cdf_gap(a, b):
    return tuple(y-x for x, y in zip(accumulate(normalized(a)), accumulate(normalized(b))))


def margins(ds, a, b, length):
    """Minimum U_b - U_a at the labels, on shared bins and on separate bins."""
    edge = edges(ds)
    u = [q.response(2*length/d)[0] for d in edge]
    p, r = normalized(a), normalized(b)
    delta = [float(y-x) for x, y in zip(p, r)]
    fixed = math.fsum(g*q.response(2*length/d)[0] for d, g in zip(ds, delta))
    shared = math.fsum(g*(low if g >= 0 else high)
                       for g, high, low in zip(delta, u, u[1:]))
    separate = math.fsum(float(y)*low - float(x)*high
                         for x, y, high, low in zip(p, r, u, u[1:]))
    if separate > shared+1e-13 or shared > fixed+1e-13:
        raise ArithmeticError('uncertainty sets must be nested')
    return fixed, shared, separate


def threshold(shared, separate):
    """First allowed fraction of unmatched within-bin distributions permitting a tie."""
    if shared <= 0:
        return 0.
    if separate > 0:
        return math.inf
    return shared/(shared-separate)


def direct(ds, h, length):
    """Independent unrearranged 2,000-mode series for the occupied labels."""
    def response(d):
        z = math.pi*2*length/d
        return 1 - 6/math.pi**2*math.fsum(
            math.exp(-(n*z)**2)/n**2 for n in range(1, 2001))
    return sum(h)/math.fsum(w*response(d) for w, d in zip(h, ds) if w)


def analyze(ds, a, b):
    scenarios = [('reported', a, b)]
    for label, fixed in [('rounded_positive', True), ('rounded_all', False)]:
        scenarios.append((label, extreme(a, True, fixed), extreme(b, False, fixed)))
    print('Smallest and largest cumulative volume differences B minus A')
    for label, x, y in scenarios:
        gaps = cdf_gap(x, y)
        print(label, float(min(gaps)), float(max(gaps)))
    for length in q.LENGTHS:
        row = dict(length_um=length)
        for tag, values in [('A', a), ('B', b)]:
            exact = curve.analyze(tag, ds, values, length)
            value = exact['reconstructed_floor']
            if not math.isclose(value, direct(ds, values, length), rel_tol=2e-12):
                raise ArithmeticError('direct series disagreement')
            row['floor_'+tag] = value
            row['area_minus_percentile_factor_'+tag] = exact['c36_factor'] - exact['next_factor']
        for name, x, y in scenarios:
            bounds = margins(ds, x, y, length)
            for kind, val in zip(('label', 'shared', 'separate'), bounds):
                row[name+'_'+kind] = val
            row[name+'_tie_fraction'] = threshold(*bounds[1:])
        yield row


def encode(rows):
    rows = list(rows)
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator='\n')
    writer.writerow(rows[0])
    for row in rows:
        writer.writerow(format(x, '.11g') for x in row.values())
    return buf.getvalue().encode()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workbook', required=True, type=Path)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    data = encode(analyze(*source(args.workbook)))
    if args.write:
        OUTPUT.write_bytes(data)
    elif OUTPUT.read_bytes() != data:
        raise SystemExit('C38 model results changed')
    print('Checked C38 across eight lengths, three weight and three size assumptions.')
