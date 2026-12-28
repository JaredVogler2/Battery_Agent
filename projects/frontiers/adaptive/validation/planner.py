"""Replay a measured log, reject inconsistent readings, suggest one offline trial.

Run with a CSV on stdin. This utility has no device interface.
"""
import argparse
import csv
import json
import sys
from inverse import num
from retime import Meter, Trial
from surface import Surface


COLUMNS = ["start_h", "rate_pp_h", "drift_h", "error_pp", "report_pp"]


def plan(stream, *, speed, penalty, cap, target, reference, rates, drift, error):
    prior = Surface(speed, penalty, cap)
    t, ref = num(target), num(reference)
    data = csv.reader(stream, strict=True)
    if next(data, None) != COLUMNS:
        raise ValueError("Expected columns " + ",".join(COLUMNS))
    count = 0
    for count, row in enumerate(data, 1):
        try:
            h, r, d, e, z = map(num, row)
            prior = prior.observe(Trial(h, Meter.fixed(r, d, e)), z)
        except ValueError as exc:
            raise ValueError(f"Reading {count} rejected. {exc}") from exc
    lim = prior.limits(t, ref)
    trial = prior.select(t, ref, [Meter.fixed(r, drift, error) for r in rates])
    adv = prior.challenge(t, ref, trial)
    if adv.width != prior.width(t, ref, trial):
        raise ArithmeticError("Worst width check failed")
    return {
        "scope": "Offline conditional design only. No safety or operating recommendation.",
        "records": count, "cap_pp": cap, "speed_pp_h": speed, "penalty_h": penalty,
        "target_h": t, "reference_pp_h": ref,
        "low_pp": lim.low, "high_pp": lim.high, "width_pp": lim.width,
        "strict_improvement_guaranteed": adv.width < lim.width,
        "candidate": {"start_h": trial.start, "rate_pp_h": trial.meter.slow,
                      "drift_h": trial.meter.drift, "error_pp": trial.meter.error},
        "worst_case": {"possible_report_pp": adv.report, "low_pp": adv.low, "high_pp": adv.high,
                       "width_pp": adv.width},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("speed", "penalty", "cap", "target", "reference", "drift", "error"):
        parser.add_argument("--" + key, type=num, required=True)
    parser.add_argument("--rates", type=num, nargs="+", required=True)
    try:
        out = plan(sys.stdin, **vars(parser.parse_args()))
    except (ValueError, ZeroDivisionError, csv.Error) as err:
        parser.error(str(err))
    print(json.dumps(out, default=str, indent=2))


if __name__ == "__main__":
    main()
