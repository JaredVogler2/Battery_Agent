"""Exact checks of adaptive Bellman steps, with or without an observed stop time."""
import argparse
import csv
from fractions import Fraction as Q
from io import StringIO
from itertools import product
from math import inf
from pathlib import Path
from random import Random
import sys

from enumerate_lp import Row, eliminate
from grid import regions

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from endpoint import observe, same_end
from inverse import Incompatible
from retime import Band, Meter, Trial, best_trial, extremes
from sequence import Sequence


def continuation(game, remaining):
    """A child width is min(y-x, max_i(a_i x + b_i y + c_i))."""
    if not remaining:
        yield -1, 1, 0
        return
    m, k = game.meter, game.speed
    a, b, d = k/m.slow, k/m.fast, 2*m.error
    yield 0, 0, d
    denom = 2-b if game.stamped else 1+a-b
    c = 2-a-b if game.stamped else 1-b
    yield 0, (a-b)/denom, (2*k*m.drift+c*d)/denom
    for p, s, g in game.forms(remaining):
        yield -p/s, 1/s, -g/s


def verify(game, t, band, n, claim=None):
    """Compare the claimed value and start to all report pairs and all starts."""
    m = game.meter
    lim = band.limits(t)
    claimed = game.value(lim.low, lim.high, n) if claim is None else claim
    start = game.trial(band, t, n).start
    slots = list(regions(t, band.speed, band.cap, (m.slow, m.fast, m.drift, m.error),
                         floors=band.floors, roofs=band.roofs, stamped=game.stamped))
    covered = []
    for first, second in product(slots, repeat=2):
        shared = []
        # Two worlds share start, report, and optionally the actual stop time.
        # They may have different inventories x,y at the target.
        for j, poly in enumerate((first, second)):
            for (b, h, z, coeff, *stamp), _ in poly:
                shared.append((Row((b, h, z, *stamp, (1-j)*coeff, j*coeff)), False))
        zeros = (Q(0),) * (2 + int(game.stamped))
        gap = Row((-claimed, *zeros, Q(-1), Q(1)))
        for p, r, c in continuation(game, n-1):
            # A report supports child width >= claimed iff both inequalities
            # hold for some pair and affine term. Strict versions test >.
            if p*lim.low+r*lim.high+c < claimed:
                continue
            term = Row((c-claimed, *zeros, Q(p), Q(r)))
            weak = eliminate(shared + [(gap, False), (term, False)], 1)
            if weak is None:
                continue
            lo = max(-b for (b, slope), _ in weak if slope == 1)
            hi = min((b for (b, slope), _ in weak if slope == -1), default=inf)
            if lo <= hi:
                covered.append((lo, hi))
            if lo <= start <= hi:
                strict = eliminate(shared + [(gap, True), (term, True)], 1)
                if strict is not None and all(
                        b+s*start > 0 or (not flag and b+s*start == 0)
                        for (b, s), flag in strict):
                    raise AssertionError(('Worse report at proposed start', game, t, lim, n))
    end = m.drift
    for left, right in sorted(covered):
        if left > end:
            break
        end = max(end, right)
    if end != inf:
        raise AssertionError(('Better start after', end, game, t, lim, n))


def cases():
    for s, f in ((147, 153), (150, 150), (145, 155), (125, 175)):
        for d, e in ((0, 0), (Q(1, 60), Q(1, 4))):
            for stamp in (False, True):
                game = Sequence(65, 100, Meter(s, f, d, e), stamp)
                for n in range(1, 7):
                    yield s == 147 and n <= 4, 'F20', (game, Q(27, 20), Band(65), n)
    for stamp, history, size in ((False, False, 80), (True, False, 80), (True, True, 30)):
        rng = Random(114 if history else 953 if stamp else 6666)
        for i in range(size):
            k = Q(rng.randrange(1, 10))
            s = k+rng.randrange(1, 6)
            f = s+rng.randrange(7)
            d, e = Q(rng.randrange(7), 20), Q(rng.randrange(6), 5)
            cap = rng.randrange(10, 30)
            a, b = sorted(rng.sample(range(cap+1), 2))
            t = 2*d+cap/s
            u = t/2 if history else t
            meter = Meter(s, f, d, min(e, f*d) if stamp else e)
            band = Band(k, cap, ((u, a),), ((u, b),))
            game = Sequence(k, cap, meter, stamp)
            for n in range(1, 4 if stamp else 5):
                yield i < 6, 'history' if history else 'random', (game, t, band, n)


def check_one_step(quick):
    rng = Random(210)
    count = 48 if quick else 1200
    for i in range(count):
        k = Q(rng.randrange(1, 19), 2)
        s = k+Q(rng.randrange(1, 9), 3)
        f = s if i % 4 == 0 else s+Q(rng.randrange(1, 35), 3)
        d, e = Q(rng.randrange(16), 12), Q(rng.randrange(10), 7)
        cap = Q(rng.randrange(1, 40))
        t = 2*d+cap/s
        a, b = sorted(rng.sample(range(int(cap)+1), 2))
        band, m = Band(k, cap, ((t, a),), ((t, b),)), Meter(s, f, d, e)
        game = Sequence(k, cap, m)
        old = extremes(band, t, best_trial(band, t, m))
        tr = game.trial(band, t, 1)
        if old.width != game.value(a, b, 1) or extremes(band, t, tr).width != old.width:
            raise AssertionError(('One-step disagreement', i))
    return count


def margins(tau, band, t, trial, x, y, report=None):
    """Linear slacks on each time segment for two worlds sharing a timestamp."""
    m, h, k = trial.meter, trial.start, band.speed
    lo = [0, m.slow*(tau-h-m.drift)]
    hi = [band.cap, m.fast*(tau-h+m.drift)]
    lo.extend(v-k*max(0, s-tau) for s, v in band.floors)
    hi.extend(v+k*max(0, tau-s) for s, v in band.roofs)
    if report is not None:
        lo.append(report-m.error)
        hi.append(report+m.error)
    floor_y, roof_x = y-k*max(0, t-tau), x+k*max(0, tau-t)
    return ([u-l for l in lo for u in hi] + [roof_x-l for l in lo] +
            [u-floor_y for u in hi] + [roof_x+2*m.error-floor_y])


def can_share(band, t, trial, x, y):
    """Check a rejection by scanning all times, without the analytical pair rule."""
    m, h = trial.meter, trial.start
    a, b = h-m.drift, h+m.drift+band.cap/m.slow
    times = sorted({a, b, t} | {s for s, _ in band.floors + band.roofs})
    cuts = [margins(v, band, t, trial, x, y) for v in times if a <= v <= b]
    for left, right in zip(cuts, cuts[1:]):
        lo, hi = Q(0), Q(1)
        for c, d in zip(left, right):
            if c < 0 and d < 0:
                break
            if c < 0:
                lo = max(lo, Q(c, c-d))
            if d < 0:
                hi = min(hi, Q(c, c-d))
        else:
            if lo <= hi:
                return True
    return False


def witnesses(quick):
    rng = Random(9984)
    count = rejected = 0
    for i in range(96 if quick else 4000):
        k, cap = Q(rng.randrange(1, 15)), rng.randrange(3, 40)
        s = k + rng.randrange(1, 9)
        f = s + rng.randrange(14)
        d = Q(rng.randrange(4), 10)
        m = Meter(s, f, d, min(Q(rng.randrange(13), 4), d*f))
        t, band = 2*d+cap/s, Band(k, cap)
        for _ in range(i % 3):
            tr = Trial(d+Q(rng.randrange(31), 10), m)
            limits = band.stops(tr)
            band = band.observe(tr, limits.low+limits.width*Q(rng.randrange(7), 6))
        tr = Trial(d+Q(rng.randrange(31), 10), m)
        limits = band.limits(t)
        a, b = limits.low, limits.high
        for x, y in ((a, b), (a, (a+b)/2), ((a+b)/2, b)):
            count += 1
            try:
                stamp, z = same_end(band, t, tr, x, y)
            except Incompatible:
                rejected += 1
                if can_share(band, t, tr, x, y):
                    raise AssertionError(('False rejection', i))
                continue
            post = observe(band, tr, z, stamp).limits(t)
            if not post.low <= x <= y <= post.high or min(margins(stamp, band, t, tr, x, y, z)) < 0:
                raise AssertionError(('Invalid shared observation', i))
    return count, rejected


def results(quick):
    counts = {}
    for short, tag, case in cases():
        if quick and not short:
            continue
        verify(*case)
        key = tag + ('_stamped' if case[0].stamped else '_hidden')
        counts[key] = counts.get(key, 0)+1
    out = StringIO()
    w = csv.writer(out, lineterminator='\n')
    w.writerow(('check', 'cases', 'compatible', 'incompatible'))
    for name, n in counts.items():
        w.writerow((name, n, '', ''))
    w.writerow(('one_step_comparison', check_one_step(quick), '', ''))
    total, rejected = witnesses(quick)
    w.writerow(('timestamp_pairs', total, total-rejected, rejected))
    return out.getvalue()


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--full', action='store_true')
    cli.add_argument('--write', action='store_true')
    args = cli.parse_args()
    dest = HERE / ('bellman_full.csv' if args.full else 'bellman.csv')
    text = results(not args.full)
    if args.write:
        dest.write_text(text)
    elif dest.read_text() != text:
        raise SystemExit('Saved summary differs')
    print(text, end='')
