"""Continuous adversarial report sweep and explicit fixed-curve witnesses."""
from fractions import Fraction as R
from retime import Band, Meter, Trial
from sequence import Sequence
from solve import HERE, TARGET, fmt, table


def future_cost(sequence, band, t, trial, remaining):
    """Maximize the next optimal cost over the whole feasible report interval.

    The posterior endpoints are piecewise affine. On each linear piece,
    the value function is a maximum of terms individually clipped by width.
    Test both ends and every crossing of a term with width.
    """
    A, B, H, j, D = sequence.params
    lim, z = band.limits(t), band.stops(trial)
    a, b = lim.low, lim.high
    x = (t - trial.start) * sequence.speed
    e = trial.meter.error
    lo, hi = z.low - e, z.high + e
    cuts = {lo, hi, a + e, b - e, (a - x + j) / (1 - A) + e, (b - x - j) / (1 - B) - e,
            (x - j) / A + e, (x + j) / B - e}
    pts = sorted(u for u in cuts if lo <= u <= hi)
    options = [(R(0), R(0), D), (R(0), H / (1 + H), (2 * j + (1 - B) * D) / (1 + H))]
    options += [(-p / s, 1 / s, -c / s) for p, s, c in sequence.forms(remaining)]

    bounds = [band.observe(trial, report).limits(t) for report in pts]
    actions = [(sequence.value(v.low, v.high, remaining), report)
               for v, report in zip(bounds, pts)]
    for k, (v, w) in enumerate(zip(bounds, bounds[1:])):
        for f, g, c in options:
            left = v.width - f * v.low - g * v.high - c
            right = w.width - f * w.low - g * w.high - c
            if left * right < 0:
                alpha = left / (left - right)
                report = pts[k] + alpha * (pts[k + 1] - pts[k])
                width = v.width + alpha * (w.width - v.width)
                actions.append((width, report))
    return max(actions)


def settings(fixed, trial, report):
    """An actual start, rate and charge on the least curve after pinning a target."""
    m, h = trial.meter, trial.start
    q = max(report - m.error, fixed.stops(trial).low)
    first = h - m.drift + q / m.fast
    if q:
        time = max(first, min(u - (y - q) / fixed.speed for u, y in fixed.floors if y >= q))
        rate = max(m.slow, q / (time - h + m.drift))
    else:
        time, rate = first, m.fast
    actual = time - q / rate
    if not (m.slow <= rate <= m.fast and abs(h - actual) <= m.drift and
            abs(q - report) <= m.error and fixed.limits(time).low == q):
        raise ArithmeticError("Bad specimen witness")
    return actual, rate, q


def results():
    values, save = table("slow fast drift_h error_pp budget diameter_pp exact_pp floor_pp first_start_h pieces")
    traces, write = table("slow fast drift_h error_pp budget step start_h report_pp prior_lo prior_hi new_lo new_hi")
    worlds, log = table("slow fast drift_h error_pp budget target_pp curve step start_h actual_h actual_rate "
                        "actual_q report_pp")
    for low, high in ((150, 150), (147, 153), (145, 155), (125, 175)):
        for d, e in ((0, 0), (R(1, 60), R(1, 4))):
            game = Sequence(65, 100, Meter(low, high, d, e))
            for n in range(1, 7):
                band = Band(65)
                width = game.value(0, 100, n)
                schedule = []
                key = [low, high, d, e, n]
                for i in range(n):
                    lim = band.limits(TARGET)
                    tr = game.trial(band, TARGET, n - i)
                    cost, report = future_cost(game, band, TARGET, tr, n - i - 1)
                    if cost != width:
                        raise ArithmeticError((key, i, cost, width, lim))
                    schedule.append((tr, report))
                    band = band.observe(tr, report)
                    post = band.limits(TARGET)
                    write(key + [i + 1, tr.start, report, lim.low, lim.high, post.low, post.high])
                save(key + [fmt(width), width, fmt(game.floor(100)), schedule[0][0].start, len(game.forms(n))])
                for name, y in (("low", post.low), ("high", post.high)):
                    fixed = band.exact(TARGET, y)
                    for i, (tr, report) in enumerate(schedule, 1):
                        actual, rate, q = settings(fixed, tr, report)
                        log(key + [y, name, i, tr.start, actual, rate, q, report])
    return {"budgets.csv": values.getvalue(), "sequences.csv": traces.getvalue(),
            "worlds.csv": worlds.getvalue()}


if __name__ == "__main__":
    for name, body in results().items():
        (HERE / name).write_text(body)
