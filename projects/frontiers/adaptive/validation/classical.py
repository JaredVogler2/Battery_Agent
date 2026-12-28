"""Compare Chernous'ko (1968) Eq. 2.13 with the calibrated clock model."""
from fractions import Fraction as R
from inverse import num
from retime import Band, Meter, best_trial, width_at
from solve import HERE, TARGET, fmt, table


def diameter(w, m, M, error):
    w, m, M, error = map(num, (w, m, M, error))
    if not (0 < m <= M and w >= 0 and error >= 0):
        raise ValueError("Bad slope, diameter or error")
    if w <= 2 * error / m:
        return w
    if w <= 4 * error / m:
        return 2 * error / m
    return w * (1 - m / M) / 2 + 2 * error / M


def results():
    out, emit = table("speed rate drift_h error_pp prior_width old_inflated_error old_bound exact_width")
    for L in (35, 65):
        for r in (75, 100, 150):
            for delta in (0, R(1, 60)):
                for w in (100, 20, 5, 1):
                    e = R(1, 4)
                    prior = Band(L, 100, (), ((TARGET, w),))
                    m = Meter.fixed(r, delta, e)
                    M = R(r, r - L)
                    radius = e + M * L * delta
                    old = diameter(w, 1, M, radius)
                    new = width_at(prior, TARGET, best_trial(prior, TARGET, m))
                    if old < new or (not delta and old != new):
                        raise ArithmeticError("Bound failed")
                    emit([L, r, delta, e, w, radius, fmt(old), fmt(new)])
    return out.getvalue()


if __name__ == "__main__":
    (HERE / "classical.csv").write_text(results())
