"""Independent endpoint replay examples and guaranteed bounds."""
from fractions import Fraction as R
from endpoint import limits, observe, same_end
from retime import Band, Meter
from sequence import Sequence
from solve import HERE, TARGET, table, fmt


def cost(game, band, t, trial, remaining):
    """Realize each edge as two curves with identical reported time and charge."""
    A, B, H, j, D = game.params
    lim = band.limits(t)
    a, b = lim.low, lim.high
    x = game.speed * (t - trial.start)
    # On an off-center trial the same branch can control both edges.
    # Check the union of early and late cases before clipping at the prior.
    left = a, min(b, max(a + D, x + j + (1 - B) * (a + D), (a - x + j) / (1 - A) + D))
    right = max(a, min(b - D, (1 - A) * (b - D) + x - j, (b - x - j) / (1 - B) - D)), b
    candidates = []
    for lo, hi in (left, right):
        end, report = same_end(band, t, trial, lo, hi)
        post = observe(band, trial, report, end)
        lim = post.limits(t)
        if not lim.low <= lo <= hi <= lim.high:
            raise ArithmeticError("Shared end rejected")
        candidates.append((game.value(lim.low, lim.high, remaining), end, report))
    return max(candidates)


def settings(fixed, trial, end, report):
    """Witness settings for the same least curve in every trial."""
    q = fixed.limits(end).low
    h, m = trial.start, trial.meter
    rate = max(m.slow, q / (end - h + m.drift)) if q else m.fast
    start = end - q / rate
    if not (m.slow <= rate <= m.fast and abs(h - start) <= m.drift and abs(q - report) <= m.error):
        raise ArithmeticError("No witness")
    return start, rate, q


def results():
    out, put = table("drift_h error_pp samples stamp_error_s lower_pp upper_pp limit_pp first_h")
    paths, save = table("drift_h error_pp budget step start_h end_h report_pp low_pp high_pp")
    worlds, log = table("drift_h error_pp budget curve target_pp step start_h end_h report_pp "
                        "actual_start_h actual_rate actual_charge")
    for d, e in ((0, 0), (R(1, 60), R(1, 4))):
        m = Meter(147, 153, d, e)
        timed = Sequence(65, 100, m, True)
        blind = Sequence(65, 100, m)
        for n in range(1, 7):
            band = Band(65)
            key = [d, e, n]
            for sec in (0, 1, 10, 15, 30, 45, 60, 90, 120):
                eta = R(sec, 3600)
                lo, hi, trial = limits(band, TARGET, m, eta, n)
                if hi != lo:
                    raise ArithmeticError("Timing sweep has an unresolved case")
                floor = min(blind.floor(100), max(timed.floor(100), 2 * (m.error + eta * 65)))
                put(key + [sec, fmt(lo), fmt(hi), fmt(floor), trial.start])
            goal = timed.value(0, 100, n)
            steps = []
            for i in range(n):
                trial = timed.trial(band, TARGET, n - i)
                width, end, report = cost(timed, band, TARGET, trial, n - i - 1)
                if width != goal:
                    raise ArithmeticError("Unattained cost")
                band = observe(band, trial, report, end)
                lim = band.limits(TARGET)
                steps.append((trial, end, report))
                save(key + [i + 1, trial.start, end, report, lim.low, lim.high])
            for name, y in (("low", lim.low), ("high", lim.high)):
                fixed = band.exact(TARGET, y)
                for i, (trial, end, report) in enumerate(steps, 1):
                    log(key + [name, y, i, trial.start, end, report, *settings(fixed, trial, end, report)])
    return {"timing.csv": out.getvalue(), "timed_paths.csv": paths.getvalue(),
            "timed_worlds.csv": worlds.getvalue()}


if __name__ == "__main__":
    for name, body in results().items():
        (HERE / name).write_text(body)
