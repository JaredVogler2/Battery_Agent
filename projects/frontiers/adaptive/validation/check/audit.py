"""Exact domain comparison for small configurations and the F20 marker sweep."""
import csv
from fractions import Fraction as Q
from io import StringIO
from itertools import combinations_with_replacement, product
from math import inf
from pathlib import Path
from random import Random
import sys

import floor
from horizon import CAP, FAST, K, SLOW, T
from enumerate_lp import project
from grid import adversaries, coverage, worst

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from inverse import Family, Incompatible, Reading
from retime import Band, Meter, best_trial, extremes
from surface import Surface


def sweep():
    # Read the upstream S11 marker rows directly rather than the fitted outputs.
    with (HERE.parent.parent / 'markers.csv').open() as f:
        markers = [(Q(z['hours']), (Q(1103, 2)-Q(z['y']))*25/108)
                   for z in csv.DictReader(f)]
    for rate, err, speed in product((50, 60, 75, 90, 100), (0, 1), (20, 25, 30, 40, 50, 75, 100)):
        yield [(h, rate, q-err, q+err) for h, q in markers], Q(27, 20), speed, 100


def exhaustive():
    bands = [(0, 0), (0, 1), (1, 1), (1, 2), (2, 2), (1, None)]
    types = [(h, r, a, b) for h, r, (a, b) in product((0, 1), (1, 2), bands)]
    for pair in combinations_with_replacement(types, 2):
        for t, k in product((0, Q(1, 2), 1), range(4)):
            yield pair, t, k, 2


def triples():
    rng = Random(203110)
    for _ in range(100):
        rows = []
        for _ in range(3):
            a, b = sorted(rng.sample(range(6), 2))
            rows.append((Q(rng.randrange(4), 2), rng.randrange(1, 5),
                         a, rng.choice((a, b, b, None))))
        yield rows, Q(rng.randrange(7), 3), rng.randrange(6), 4


def compare(case):
    rows, t, speed, cap = case
    domain = project(rows, t, speed, cap)
    try:
        fam = Family([Reading(*row) for row in rows], speed, cap)
        lim = fam.limits(t)
        result = [(lim.low, lim.high, lim.closed_low, lim.closed_high)]
    except Incompatible:
        result = []
    if domain != result:
        raise AssertionError((case, domain, result))
    return domain


def domains():
    out = StringIO()
    csvout = csv.writer(out, lineterminator='\n')
    csvout.writerow(('set', 'cases', 'incompatible', 'open_low', 'open_high', 'point', 'mismatches'))
    for name, cases in [('S11', sweep()), ('pairs', exhaustive()), ('triples', triples())]:
        domains = [compare(case) for case in cases]
        feasible = [v[0] for v in domains if v]
        csvout.writerow((name, len(domains), len(domains)-len(feasible),
                         sum(not z[2] for z in feasible), sum(not z[3] for z in feasible),
                         sum(z[0] == z[1] for z in feasible), 0))
    return out.getvalue()


def controls():
    rng = Random(180009)
    for n in range(200):
        t, k, cap = Q(rng.randrange(40), 4), Q(rng.randrange(8)), Q(rng.randrange(1, 24))
        penalty = Q(rng.randrange(10), 3)
        slow = k + Q(rng.randrange(1, 9), 3)
        fast = slow if n % 3 else slow + Q(rng.randrange(1, 16), 2)
        meter = slow, fast, Q(rng.randrange(16), 8), Q(rng.randrange(10), 4)
        r = Q(rng.randrange(1, 15)) if n % 3 == 1 else None
        a, b = sorted(rng.sample(range(int(cap+1)), 2))
        floor = ((t, r, a),) if r else ((t, a),)
        roof = ((t, r, b),) if r else ((t, b),)
        tag = 'surface' if r else 'fixed' if slow == fast else 'uncertain'
        yield tag, (t, k, cap, meter, r, penalty, floor, roof)
    yield 'history', (2, 3, 20, (5, 7, 0, 1), None, 0, ((0, 5),), ((3, 12),))
    yield 'history', (2, 3, 20, (4, 4, 1, 1), 5, 2, ((1, 4, 4),), ((1, 5, 9),))
    for p in (0, Q(1, 100), Q(1, 20), Q(1, 10), Q(1, 5), Q(3, 10), Q(1, 2), 1):
        for r in (75, 100, 125, 150):
            m = r, r, Q(1, 60), Q(1, 4)
            yield 'F20 first step', (Q(27, 20), 65, 100, m, 75, p, (), ())


def designs():
    counts = {}
    for name, case in controls():
        t, k, cap, m, r, p, lower, upper = case
        polys = list(adversaries(*case))
        if r is None:
            band = Band(k, cap, lower, upper)
            tr = best_trial(band, t, Meter(*m))
            opt = extremes(band, t, tr)
            posterior = band.observe(tr, opt.report).limits(t)
        else:
            surface = Surface(k, p, cap, lower, upper)
            tr = surface.select(t, r, [Meter(*m)])
            opt = surface.challenge(t, r, tr)
            if opt.width != surface.width(t, r, tr):
                raise AssertionError('Surface closed form')
            posterior = surface.observe(tr, opt.report).limits(t, r)
        if worst(polys, tr.start) != opt.width or coverage(polys, opt.width) != (m[2], inf):
            raise AssertionError(('Global optimum', case))
        if (opt.low, opt.high) != (posterior.low, posterior.high):
            raise AssertionError(('Unattained', case))
        n, early, zero = counts.get(name, (0, 0, 0))
        counts[name] = n+1, early+(t < m[2]), zero+(k == 0)
    out = StringIO()
    w = csv.writer(out, lineterminator='\n')
    w.writerow(('group', 'cases', 'target_before_min_start', 'zero_speed', 'mismatches'))
    for key, values in counts.items():
        w.writerow((key, *values, 0))
    return out.getvalue()


def twin_reports():
    """Feed the same common reports from two hidden curves to the F20 greedy rule."""
    out = StringIO()
    w = csv.writer(out, lineterminator='\n')
    w.writerow(('drift_h', 'error_pp', 'step', 'start_h', 'report_pp',
                'lower_world_pp', 'upper_world_pp', 'posterior_low_pp', 'posterior_high_pp'))
    for d, e in ((Q(0), Q(0)), (Q(1, 60), Q(1, 4))):
        meter = SLOW, FAST, d, e
        (low, _, _), (high, _, _), report = floor.indistinguishable(T, K, CAP, meter)
        prior = Band(K)
        for i in range(6):
            tr = best_trial(prior, T, Meter(*meter))
            z = report(tr.start)
            prior = prior.observe(tr, z)
            limits = prior.limits(T)
            if not limits.low <= low(T) < high(T) <= limits.high:
                raise AssertionError('Hidden world lost')
            data = tr.start, z, low(T), high(T), limits.low, limits.high
            w.writerow([d, e, i+1, *(f'{float(v):.8f}' for v in data)])
    return out.getvalue()


if __name__ == '__main__':
    for name, generate in [('domains', domains), ('designs', designs), ('twins', twin_reports)]:
        (HERE / (name + '.csv')).write_text(generate())
