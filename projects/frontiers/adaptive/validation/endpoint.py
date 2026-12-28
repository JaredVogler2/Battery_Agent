"""Condition a trial on an independent end timestamp as well as reported charge."""
from inverse import Incompatible, num
from retime import Band, Meter, Trial
from sequence import Sequence


def observe(band, trial, report, stamp, uncertainty=0):
    """Exact update for a clock observation of h_actual + q/r_actual."""
    m, h = trial.meter, trial.start
    band.check(m)
    z, time, eta = num(report), num(stamp), num(uncertainty)
    if eta < 0:
        raise ValueError("Negative clock error budget")
    early, late = time - eta, time + eta
    lo = max(num(0), z - m.error, m.slow * (early - h - m.drift))
    hi = min(band.cap, z + m.error, m.fast * (late - h + m.drift))
    if lo > hi:
        raise Incompatible("No admissible discharge fits this timing and charge band")
    lower = (min(late, h + m.drift + lo / m.slow), lo)
    upper = (max(early, h - m.drift + hi / m.fast), hi)
    return Band(band.speed, band.cap, band.floors + (lower,), band.roofs + (upper,))


def limits(band, t, meter, uncertainty, n):
    """Provable lower/upper limits on the best worst-case diameter after n reports.

    Effective timing error is measured on the same elapsed clock as the target.
    Exact under the conditions in endpoint.md. The returned trial guarantees the upper limit.
    """
    eta, t = num(uncertainty), num(t)
    if eta < 0:
        raise ValueError("Negative time tolerance")
    blind = Sequence(band.speed, band.cap, meter)
    timed = Sequence(band.speed, band.cap, meter, stamped=True)
    prev = band.limits(t)
    a, b = prev.low, prev.high
    base, exact = blind.value(a, b, n), timed.value(a, b, n)
    gate = 2 * (meter.error + eta * band.speed)
    # Any pair achievable without the stamp can still share a report
    # if even the widest separating end times fit the new budget.
    span = 2 * meter.drift + b * (1 / meter.slow - 1 / meter.fast) - 2 * meter.error / meter.slow
    if 2 * eta >= span:
        return base, base, blind.trial(band, t, n)
    floor = min(b - a, blind.floor(b), gate)
    lower = max(exact, floor)
    if max(exact, gate) < base:
        return lower, max(exact, gate), timed.trial(band, t, n)
    return lower, base, blind.trial(band, t, n)


def pair_curves(band, t, lo, hi):
    """Return F_low,F_high agreeing outside the shortest separating time interval.

    Each curve is clipped against the whole prior. All arguments are exact.
    """
    t, lo, hi = num(t), num(lo), num(hi)
    allowed = band.limits(t)
    if not allowed.low <= lo <= hi <= allowed.high:
        raise Incompatible("Outside the prior")

    def clamp(s, x):
        p = band.limits(s)
        return max(p.low, min(p.high, x))

    def low(s):
        s = num(s)
        return clamp(s, min(hi, lo + band.speed * max(0, s - t)))

    def high(s):
        s = num(s)
        return clamp(s, max(lo, hi - band.speed * max(0, t - s)))

    return low, high


def same_end(band, t, trial, lo, hi):
    """Produce a shared end time and charge report for an indistinguishable pair.

    The two worlds have different allowed actual starts and rates.
    """
    t, lo, hi = num(t), num(lo), num(hi)
    m, h, L = trial.meter, trial.start, band.speed
    band.check(m)
    if m.error > m.drift * m.fast:
        raise ValueError("Clock may resolve charge by itself. Outside the stamped theorem.")
    low, high = pair_curves(band, t, lo, hi)
    A, B, D, j, x = L / m.slow, L / m.fast, 2 * m.error, L * m.drift, L * (t - h)
    early = hi - lo <= max(D, x + j + (1 - B) * D - B * lo)
    late = hi - lo <= max(D, A * hi - x + j + (1 - A) * D)
    if early:
        # Fastest, earliest stop of the high world.
        u = max([num(0)] + [y - L * max(0, s - h + m.drift - y / m.fast) / (1 - B)
                             for s, y in band.floors + ((t, hi),)])
        # The high world's additional floor lo before T is capped by the prior roof.
        # If this shortens a pre-gap trajectory, evaluate the projected anchor instead.
        cap = band.stops(Trial(h - m.drift, Meter.fixed(m.fast))).high
        q = min(cap, max(lo, u))
        end = h - m.drift + q / m.fast
    elif late:
        # Slowest, latest stop of the low world.
        u = min([band.cap] + [y + L * max(0, h + m.drift + y / m.slow - s) / (1 - A)
                              for s, y in band.roofs + ((t, lo),)])
        bot = band.stops(Trial(h + m.drift, Meter.fixed(m.slow))).low
        q = max(bot, min(hi, u))
        end = h + m.drift + q / m.slow
    else:
        raise Incompatible("End timestamps distinguish this pair")
    q1, q2 = low(end), high(end)
    if not 0 <= q2 - q1 <= D:
        raise ArithmeticError("No common report")
    for q in (q1, q2):
        if not h - m.drift + q / m.fast <= end <= h + m.drift + q / m.slow:
            raise ArithmeticError("No common end")
    return end, (q1 + q2) / 2
