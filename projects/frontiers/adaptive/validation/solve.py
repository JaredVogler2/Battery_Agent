"""Replay the pre-specified recovery limits. Always retain infeasibilities."""
import csv
from fractions import Fraction as R
from io import StringIO
from pathlib import Path

from inverse import Family, Incompatible, Reading
from retime import Band, Meter, Trial

HERE = Path(__file__).resolve().parent
TARGET = R(27, 20)
RATES = (50, 60, 75, 90, 100)
SPEEDS = (20, 25, 30, 40, 50, 75, 100)


def readings(rate, error):
    with (HERE.parent / "markers.csv").open() as f:
        for row in csv.DictReader(f):
            q = (R("551.5") - R(row["y"])) * 100 / 432
            yield Reading(row["hours"], rate, q - error, q + error)


def fast_band(rate, error, speed):
    prior = Band(speed)
    for row in readings(rate, error):
        t = Trial(row.h, Meter.fixed(rate, 0, error))
        prior = prior.observe(t, row.low + error)
    return prior


def min_speed(data):
    """For increasing, disjoint charge bands at a single delivery rate."""
    speeds = []
    for i, a in enumerate(data):
        for j in range(i + 1, len(data)):
            b = data[j]
            if not (a.h < b.h and a.rate == b.rate and a.high < b.low):
                raise ValueError("Need strictly ordered hours and readings at a common rate")
            delta = b.low - a.high
            speeds.append((delta / (b.h - a.h + delta / a.rate), i + 1, j + 1))
    return max(speeds)


def fmt(value):
    return f"{float(value):.8f}"


def table(fields):
    f = StringIO()
    writer = csv.writer(f, lineterminator="\n")
    writer.writerow(fields.split())
    return f, writer.writerow


def results():
    sweep, add = table("rate error speed status target_h low_pp high_pp low_closed high_closed")
    proof, emit = table("rate error speed endpoint index time_h value_pp")
    floors, save = table("rate error bound_exact bound_pp_h first_row last_row")
    for rate in RATES:
        for error in (0, 1):
            rows = tuple(readings(rate, error))
            bound, start, end = min_speed(rows)
            save([rate, error, bound, fmt(bound), start, end])
            Family(rows, bound)
            for speed in SPEEDS:
                try:
                    family = Family(rows, speed)
                except Incompatible:
                    if speed >= bound:
                        raise
                    add([rate, error, speed, "incompatible", TARGET, "", "", "", ""])
                    continue
                if speed < bound:
                    raise ArithmeticError("Minimum slope contradiction")
                lim = family.limits(TARGET)
                add([rate, error, speed, "compatible", TARGET, fmt(lim.low), fmt(lim.high),
                     int(lim.closed_low), int(lim.closed_high)])
                for name, y in (("low", lim.low), ("high", lim.high)):
                    anchors = family.witness(TARGET, y)
                    if family.value(anchors, TARGET) != y:
                        raise ArithmeticError("Wrong target")
                    for row in rows:
                        if not row.low <= family.simulate(anchors, row) <= row.high:
                            raise ArithmeticError("Missed a reading")
                    for j, (s, v) in enumerate(anchors):
                        emit([rate, error, speed, name, j, s, v])
    return {"limits.csv": sweep.getvalue(), "anchors.csv": proof.getvalue(),
            "minimum.csv": floors.getvalue()}


if __name__ == "__main__":
    for name, body in results().items():
        (HERE / name).write_text(body)
