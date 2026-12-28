"""Offline capacity-test design with independent timing and rate error budgets.

Reads a research log on stdin. No hardware controls or operating instructions.
"""
import argparse
import csv
import json
import sys

from endpoint import limits, observe
from inverse import num
from retime import Band, Meter, Trial
from sequence import Sequence


def plan(stream, *, speed, cap, target, slow, fast, drift, error, remaining, stamp=None):
    speed, cap, target = map(num, (speed, cap, target))
    m = Meter(slow, fast, drift, error)
    game = Sequence(speed, cap, m)
    prior = Band(speed, cap)
    header = ["nominal_h", "observed_pp"]
    if stamp is not None:
        header.append("observed_end_h")
    rows = csv.reader(stream, strict=True)
    if next(rows, None) != header:
        raise ValueError("Expected " + ",".join(header))
    used = 0
    for used, row in enumerate(rows, 1):
        try:
            if len(row) != len(header):
                raise ValueError("Column count")
            trial = Trial(row[0], m)
            if stamp is None:
                prior = prior.observe(trial, row[1])
            else:
                prior = observe(prior, trial, row[1], row[2], stamp)
        except ValueError as exc:
            raise ValueError(f"Row {used} rejected. {exc}") from exc
    lim = prior.limits(target)
    a, b = lim.low, lim.high
    if stamp is None:
        trial = game.trial(prior, target, remaining)
        lower = upper = game.value(a, b, remaining)
        floor = min(lim.width, game.floor(b))
    else:
        lower, upper, trial = limits(prior, target, m, stamp, remaining)
        exact = Sequence(speed, cap, m, True)
        floor = min(lim.width, game.floor(b), max(exact.floor(b), 2 * (speed * num(stamp) + m.error)))
    return {
        "scope": "Conditional laboratory design only. No device or safety control.",
        "target_h": target, "cap_pp": cap, "speed_limit_pp_h": speed,
        "meter": {"min_pp_h": m.slow, "max_pp_h": m.fast, "error_pp": m.error,
                  "start_error_h": m.drift, "end_error_h": stamp},
        "records": used, "remaining_specimens": remaining,
        "inventory_pp": [a, b], "current_width_pp": lim.width,
        "best_worst_width_bounds_pp": [lower, upper], "unlimited_floor_pp": floor,
        "guaranteed_strict_reduction": upper < lim.width,
        "next_nominal_start_h": trial.start if upper < lim.width else None,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("speed", "cap", "target", "slow", "fast", "drift", "error", "stamp"):
        parser.add_argument("--" + key, type=num, required=key != "stamp")
    parser.add_argument("--remaining", type=int, required=True)
    try:
        print(json.dumps(plan(sys.stdin, **vars(parser.parse_args())), indent=2, default=str))
    except (ValueError, ZeroDivisionError, csv.Error) as err:
        parser.error(str(err))
