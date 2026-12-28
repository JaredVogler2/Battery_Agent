"""C69–70. Deterministic registration and circuit checks for Niu et al., S18a/S19."""
import argparse
import csv
import hashlib
import io
from math import exp, inf, isfinite, log, sqrt
from pathlib import Path

SHA256 = '65f06b9412c54ffc7e993bdbff192d108916930e77ce82456a140f11ca445e6b'
RESULTS = Path(__file__).resolve().parents[1] / 'results'
BUDGETS = (1.05, 1.10, 1.20)


def read_pairs(path):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != SHA256:
        raise ValueError('wrong Niu source workbook SHA-256')
    import xlrd
    book = xlrd.open_workbook(file_contents=raw)
    bias = book.sheet_by_name('Supplementary Figure18')
    contact = book.sheet_by_name('Supplementary Figure19')
    if (bias.nrows, bias.ncols, contact.nrows, contact.ncols) != (17, 8, 17, 7):
        raise ValueError('unexpected dimensions')
    if contact.col_values(2) != contact.col_values(5):
        raise ValueError('unpaired contact frequencies')
    for pair, sheet, freq, x, y, ratio in [
            ('S18_-25_-40', bias, 1, 5, 3, 47/36),
            ('S18_-25_-10', bias, 1, 5, 7, 56/36),
            ('S18_-40_-10', bias, 1, 3, 7, 56/47),
            ('S19_enhanced_weak', contact, 2, 3, 6, 20.)]:
        rows = list(zip(*(sheet.col_values(i, 1) for i in (freq, x, y))))
        if not all(v > 0 and isfinite(v) for row in rows for v in row):
            raise ValueError('invalid measurement')
        if any(u[0] >= v[0] for u, v in zip(rows, rows[1:])):
            raise ValueError('unsorted frequencies')
        yield pair, rows, ratio


def gain_only(rows):
    ratios = [y/x for f, x, y in rows]
    return (max(ratios)/min(ratios))**.25


def within(rows, col):
    """Minimum log K for a single slope-constrained arm."""
    return max(log(u[col]/v[col]) - max(0., log(v[0]/u[0]))
               for u in rows for v in rows) / 2


class Registration:
    """Eliminate vertical gain, then optimize over piecewise affine log shifts."""

    def __init__(self, rows):
        self.shape = max(within(rows, 1), within(rows, 2))
        # log-frequency difference, log-amplitude difference
        self.pairs = [(log(f/g), log(y/x)) for f, x, _ in rows for g, _, y in rows]
        bound = log(rows[-1][0]/rows[0][0]/10)
        if bound <= 0:
            raise ValueError('need more than one decade for shift search')
        cuts = sorted({-bound, bound} | {t for t, _ in self.pairs if -bound < t < bound})
        self.segments = []
        for left, right in zip(cuts, cuts[1:]):
            # L=max(l0,l1+s), U=min(u0,u1+s).
            l0 = l1 = -inf
            u0 = u1 = inf
            mid = (left+right)/2
            for t, d in self.pairs:
                if t <= mid:
                    l0, u1 = max(l0, d), min(u1, d-t)
                else:
                    l1, u0 = max(l1, d-t), min(u0, d)
            # 4 log K >= max(c, p+s, m-s)
            c = max(4*self.shape, l0-u0, l1-u1)
            self.segments.append((left, right, c, l1-u0, l0-u1))

    def fixed(self, scale):
        s = log(scale)
        lower = max(d-max(0., t-s) for t, d in self.pairs)
        upper = min(d+max(0., s-t) for t, d in self.pairs)
        return exp(max(self.shape, (lower-upper)/4))

    def best(self):
        errors = []
        for left, right, c, p, m in self.segments:
            s = min(right, max(left, (m-p)/2))
            errors.append(max(c, p+s, m-s))
        return exp(min(errors)/4)

    def ranges(self, k):
        """All feasible scale intervals. Merge roundoff gaps smaller than 1e-12."""
        cap = 4*log(k)
        intervals = []
        for left, right, c, p, m in self.segments:
            lo, hi = max(left, m-cap), min(right, cap-p)
            if c > cap+1e-12 or lo > hi+1e-12:
                continue
            hi = max(lo, hi)
            if intervals and lo <= intervals[-1][1]+1e-12:
                intervals[-1] = (intervals[-1][0], max(hi, intervals[-1][1]))
            else:
                intervals.append((lo, hi))
        return [(exp(lo), exp(hi)) for lo, hi in intervals]


def reciprocal(rows):
    return [((f*x)**-2, (f*y)**-2) for f, x, y in rows]


def gain_bounds(pq, k, ratio=inf, equal=False):
    """Closed feasible interval of squared inverse gain. Empty if lo > hi."""
    if ratio < 1 or k < 1:
        raise ValueError('expected ordered resistances and K >= 1')
    boxes = [(p/k**2, p*k**2, q/k**2, q*k**2) for p, q in pq]
    return feasible_gains(boxes, ratio, equal)


def feasible_gains(boxes, ratio=inf, equal=False):
    pmax = min(box[1] for box in boxes)
    qmax = min(box[3] for box in boxes)
    lo, hi = (1., 1.) if equal else (0., inf)
    for pl, pu, ql, qu in boxes:
        hi = min(hi, qu/pl)  # intercept nonnegative
        if isfinite(ratio):
            lo = max(lo, ql/(pu+(ratio**2-1)*pmax),
                     (ql-(1-ratio**-2)*qmax)/pu)
        if not isfinite(pu):
            continue
        for pl2, _, _, qu2 in boxes:
            if not isfinite(qu2):
                continue
            # ql - a pu <= qu2 - a pl2
            coeff, rhs = pl2-pu, qu2-ql
            if coeff > 0:
                hi = min(hi, rhs/coeff)
            elif coeff < 0:
                lo = max(lo, rhs/coeff)
            elif rhs < 0:
                return inf, -inf
    return lo, hi


def circuit(pq, ratio=inf, equal=False):
    """Infimal K. Finite ratio or the limit over all ordered resistance pairs."""
    def feasible(k):
        lo, hi = gain_bounds(pq, k, ratio, equal)
        return lo <= hi
    low, high = 1., 2.
    while not feasible(high):
        high *= 2
    for _ in range(50):
        mid = (low+high)/2
        if feasible(mid):
            high = mid
        else:
            low = mid
    return high


def minimum_ratio(pq, k):
    """Smallest ratio in the closure at given K. No finite upper bound."""
    return ratio_bound([(p/k**2, p*k**2, q/k**2, q*k**2) for p, q in pq])


def ratio_bound(boxes):
    lo, a = feasible_gains(boxes)
    if lo > a or a <= 0:
        return inf
    b = max(0., max(ql-a*pu for _, pu, ql, _ in boxes))
    pmax = min(box[1] for box in boxes)
    qmax = min(box[3] for box in boxes)
    if b >= qmax:
        return inf
    return sqrt(max(1+b/(a*pmax), qmax/(qmax-b)))


def absolute_boxes(rows, eps):
    """Post hoc sensitivity to an absolute floor, fraction of each arm's peak."""
    if not 0 <= eps < 1:
        raise ValueError('expected peak fraction in [0,1)')
    dx = eps*max(x for _, x, _ in rows)
    dy = eps*max(y for _, _, y in rows)
    return [((f*(x+dx))**-2, (f*(x-dx))**-2 if x > dx else inf,
             (f*(y+dy))**-2, (f*(y-dy))**-2 if y > dy else inf)
            for f, x, y in rows]


def absolute_cost(rows, ratio):
    low, high = 0., 1.
    for _ in range(48):
        mid = (low+high)/2
        lo, hi = feasible_gains(absolute_boxes(rows, mid), ratio)
        if lo <= hi:
            high = mid
        else:
            low = mid
    return high


def score(rows, ratio, bias):
    reg = Registration(rows)
    pq = reciprocal(rows)
    values = dict(gain=gain_only(rows), shape_X=exp(within(rows, 1)),
                  shape_Y=exp(within(rows, 2)), shape_same=reg.fixed(1),
                  shape_reported=reg.fixed(ratio), shape_best=reg.best(),
                  circuit_same=circuit(pq, 1), circuit_reported=circuit(pq, ratio),
                  circuit_best=circuit(pq))
    if bias:
        values.update(equal_gain_same=circuit(pq, 1, True),
                      equal_gain_reported=circuit(pq, ratio, True),
                      equal_gain_best=circuit(pq, inf, True))
    return values


def tables(pairs):
    costs, ranges, floors = [], [], []
    for pair, rows, ratio in pairs:
        bias = pair.startswith('S18')
        whole = score(rows, ratio, bias)
        dropped = [score(rows[:i]+rows[i+1:], ratio, bias) for i in range(len(rows))]
        for model, val in whole.items():
            trials = [(d[model], row[0]) for row, d in zip(rows, dropped)]
            low = min(trials)[0]
            f = min(hz for k, hz in trials if k <= low+1e-12)
            costs.append(dict(pair=pair, model=model, reported_ratio=ratio, K=val,
                              drop_min_K=low, drop_max_K=max(trials)[0],
                              one_minimizing_drop_Hz=f))
        reg, pq = Registration(rows), reciprocal(rows)
        for label, k in [('shape_best', reg.best())] + [('fixed', k) for k in BUDGETS]:
            intervals = reg.ranges(k)
            r = minimum_ratio(pq, k)
            ranges.append(dict(pair=pair, allowance=label, K=k,
                               shape_shift_union=' | '.join(f'[{a:.9g},{b:.9g}]'
                                                            for a, b in intervals) or 'empty',
                               circuit_ratio_infimum=r if r < inf else 'infeasible'))
        floor = dict(pair=pair, same_eps=absolute_cost(rows, 1),
                     reported_eps=absolute_cost(rows, ratio), best_eps=absolute_cost(rows, inf))
        # Reverse order is a directional control. Recompute peaks on deletion.
        floor['reverse_best_eps'] = absolute_cost([(f, y, x) for f, x, y in rows], inf)
        subsets = [rows[:i]+rows[i+1:] for i in range(len(rows))]
        floor['drop_min_same_eps'] = min(absolute_cost(sub, 1) for sub in subsets)
        floor['drop_max_best_eps'] = max(absolute_cost(sub, inf) for sub in subsets)
        floor['drop_min_ratio_infimum_5pct'] = min(
            ratio_bound(absolute_boxes(sub, .05)) for sub in subsets)
        for percent in (1, 2, 5, 10):
            r = ratio_bound(absolute_boxes(rows, percent/100))
            floor[f'ratio_infimum_{percent}pct'] = r if r < inf else 'infeasible'
        floors.append(floor)
    return {'costs': costs, 'ranges': ranges, 'floors': floors}


def run(path, write=False):
    for name, data in tables(read_pairs(path)).items():
        out = io.StringIO()
        writer = csv.DictWriter(out, data[0], lineterminator='\n')
        writer.writeheader()
        for row in data:
            writer.writerow({key: f'{v:.10g}' if isinstance(v, float) else v
                             for key, v in row.items()})
        file = RESULTS / f'optical_controls_{name}.csv'
        content = out.getvalue().encode()
        if write:
            file.write_bytes(content)
        elif file.read_bytes() != content:
            raise ValueError(f'mismatch in {file}')
        print(f'{file.name}: {len(data)} rows')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workbook', required=True, type=Path)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    run(args.workbook, args.write)
