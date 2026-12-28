"""Synthetic schedules and deliberately misspecified recovery trials."""
import csv
from fractions import Fraction as R
from math import exp, factorial
from inverse import Incompatible
from retime import Band, Meter, Trial, best_trial, choose_rate, extremes, plus
from solve import HERE, TARGET, fmt, table
from surface import Surface

SPEED, REF = 65, 75
RATES = (75, 100, 125, 150)
DRIFT = R(1, 60)
ERROR = R(1, 4)


def path(order):
    with (HERE.parent / "prototype" / "inputs.csv").open() as f:
        return [(float(row["sign_or_k"]), float(row["weight"])) for row in csv.DictReader(f)
                if row["type"] == "path" and row["rate"] == "50" and row["order"] == str(order)]


def slope(order, data):
    # Triangle inequality on the individual derivative maxima.
    j = order - 1
    return j**j * exp(-j) / factorial(j) * sum(k * y for k, y in data)


def inventory(t, order, data):
    t = max(0., float(t) - int(order == 1))

    def branch(k):
        if k == 0:
            return 1.
        x = k * t
        return 1 - exp(-x) * sum(x**i / factorial(i) for i in range(order))

    return sum(y * branch(k) for k, y in data)


def model_stop(order, data, start, rate, offset, penalty, time_factor):
    h = float(start + offset)
    r = float(rate)
    loss = float(penalty) * (r - REF)
    # Uniform current can suppress the rate of recovery in the adverse scenario.
    lo, hi = 0., 100.
    for _ in range(64):
        q = (lo + hi) / 2
        accessible = max(0., inventory(h + time_factor * q / r, order, data) - loss)
        if accessible > q:
            lo = q
        else:
            hi = q
    return round(hi, 9)


def worst():
    f, save = table("case policy step rate_min rate_max start_h report_pp low_pp high_pp width_pp")
    for name, drift, error in (("exact", 0, 0), ("bounded", DRIFT, ERROR)):
        for policy in ("start_at_T", "full_150", "full_75", "select", "uncertain_150", "sign_150"):
            prior = Band(SPEED)
            binary = R(100)
            for i in range(1, 7):
                fast = Meter.fixed(150, drift, error)
                if policy == "sign_150":
                    # Retain only z >= p at a midpoint. Worst width, no selected outcome.
                    binary = min(binary, binary / 2 + error + R(SPEED, 150) * plus(150 * drift - error))
                    save([name, policy, i, 150, 150, "", "", "", "", fmt(binary)])
                    continue
                if policy == "start_at_T":
                    trial = Trial(TARGET, fast)
                elif policy == "select":
                    trial = choose_rate(prior, TARGET, Meter(75, 150, drift, error))
                else:
                    m = {"full_75": Meter.fixed(75, drift, error), "full_150": fast,
                         "uncertain_150": Meter(147, 153, drift, error)}[policy]
                    trial = best_trial(prior, TARGET, m)
                adv = extremes(prior, TARGET, trial)
                prior = prior.observe(trial, adv.report)
                if prior.limits(TARGET).width != adv.width:
                    raise ArithmeticError("Non-realizing challenge")
                save([name, policy, i, trial.meter.slow, trial.meter.fast, trial.start, adv.report,
                      adv.low, adv.high, fmt(adv.width)])
    return f.getvalue()


def design():
    f, save = table("penalty_h step rate start_h report_pp low_pp high_pp width_pp")
    for rho in map(R, ("0", ".01", ".05", ".1", ".2", ".3", ".5", "1")):
        prior = Surface(SPEED, rho)
        meters = [Meter.fixed(r, DRIFT, ERROR) for r in RATES]
        for i in range(1, 7):
            tr = prior.select(TARGET, REF, meters)
            adv = prior.challenge(TARGET, REF, tr)
            prior = prior.observe(tr, adv.report)
            if prior.limits(TARGET, REF).width != adv.width:
                raise ArithmeticError("Non-realizing surface challenge")
            save([rho, i, tr.meter.slow, tr.start, adv.report, adv.low, adv.high, fmt(adv.width)])
    return f.getvalue()


def challenge():
    f, save = table("family case step slope_bound true_target start_h rate actual_offset_h "
                    "actual_penalty_h assumed_penalty_h time_factor report_pp low_pp high_pp result miss_pp")
    cases = (
        # case, true rate penalty, assumed penalty, actual offset, recovery clock speed on discharge
        ("model", 0, 0, 0, 1),
        ("in_bounds", 0, 0, DRIFT, 1),
        ("clock_late", 0, 0, 3 * DRIFT, 1),
        ("clock_early", 0, 0, -3 * DRIFT, 1),
        ("hidden_rate", R(3, 10), 0, 0, 1),
        ("allow_rate", R(3, 10), R(3, 10), 0, 1),
        ("too_little_rate", R(3, 10), R(1, 10), 0, 1),
        ("slows_on_use", 0, 0, 0, 0.25),
    )
    meters = [Meter.fixed(r, DRIFT, ERROR) for r in RATES]
    for order, family in ((1, "P"), (5, "E")):
        data = path(order)
        bound = slope(order, data)
        true = inventory(TARGET, order, data)
        if bound > SPEED or sum(y for _, y in data) > 100:
            raise ArithmeticError("Invalid trajectory")
        for case, real, assumed, dt, alpha in cases:
            prior = Surface(SPEED, assumed)
            for i in range(1, 7):
                tr = prior.select(TARGET, REF, meters)
                r = tr.meter.slow
                q = model_stop(order, data, tr.start, r, dt, real, alpha)
                # Nearest 0.01 point. A small added meter bias for the in-budget stress.
                z = R(round(q * 100), 100) + (R(6, 25) if case == "in_bounds" else 0)
                row = [family, case, i, fmt(bound), fmt(true), tr.start, r, dt, real, assumed,
                       alpha, fmt(z)]
                try:
                    prior = prior.observe(tr, z)
                except Incompatible:
                    save(row + ["", "", "rejected", ""])
                    break
                lim = prior.limits(TARGET, REF)
                miss = max(0., float(lim.low) - true, true - float(lim.high))
                save(row + [fmt(lim.low), fmt(lim.high), "outside" if miss else "inside", fmt(miss)])
    return f.getvalue()


def results():
    return {"worst.csv": worst(), "rate_plan.csv": design(), "challenge.csv": challenge()}


if __name__ == "__main__":
    for name, body in results().items():
        (HERE / name).write_text(body)
