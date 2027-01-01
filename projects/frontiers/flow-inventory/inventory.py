"""Oxidized-equivalent balance of a liquid flow cell with one solid reservoir.

The model computes upper bounds, with neither kinetic nor thermodynamic
access guaranteed. All charge quantities are expressed in mAh. Incoming
liquid inventories are the complete reactive loop including the lines.
"""
from itertools import product
from pathlib import Path
from math import isfinite, log
import argparse
import csv
import io

HERE = Path(__file__).resolve().parent
F = 96485.33212  # C/mol
R = 8.314462618  # J/(mol K)


def inventory(mL, molar):
    """One-electron inventory before state of charge limits."""
    if not (isfinite(mL) and mL > 0 and isfinite(molar) and molar > 0):
        raise ValueError("Need positive volume and concentration")
    return F * molar * mL / 3600


def span(left, right, total):
    """Width of the interval of feasible oxidized charge in the left tank."""
    if not all(isfinite(t) for t in (left, right, total)):
        raise ValueError("Need finite inventories")
    if min(left, right, total) < 0 or total > left + right:
        raise ValueError("Impossible inventories")
    return min(left, total) - max(0, total - right)


def fill(A, C, x=.50, floor=.05, ceiling=.95):
    """Counter oxidation fraction preserving both ideal maxima if qualified."""
    if not (0 < A < C and isfinite(C) and 0 <= floor <= x <= ceiling <= 1
            and ceiling > floor):
        raise ValueError("Require a larger counter and an allowed initial state")
    return floor + A * (ceiling - x) / C


def assess(A, C, y, P, excess=0, x=.50, floor=.05, ceiling=.95):
    """Counter fraction y, initial oxidized solid charge P above its floor,
    excess of P over the maximum recurring oxidized solid charge.

    Return the excess over the balanced liquid inventory and the two
    separate swing ceilings before and after adding that solid.
    """
    if not (0 <= floor <= min(x, y) <= max(x, y) <= ceiling <= 1
            and floor < ceiling and 0 <= P and excess <= P
            and all(isfinite(t) for t in (x, y, A, C, P, excess))
            and min(A, C) > 0):
        raise ValueError("Invalid fill, volume, or solid window")
    a, b = (ceiling - floor) * A, (ceiling - floor) * C
    z = (x - floor) * A + (y - floor) * C
    # Roundoff at the full-inventory boundary can be a few ulps.
    if z + excess > a + b + 1e-10:
        raise ValueError("No recurring state fits the stated inventory")
    return (z - a, span(a, b, min(a + b, z)),
            span(a + P - excess, b, min(a + P - excess + b, z + P)))


def design():
    """Return the proposed 25/45 mL test matrix in CSV form."""
    stream = io.StringIO()
    out = csv.writer(stream, lineterminator="\n")
    out.writerow(("floor", "ceiling", "P_mAh", "solid_excess_mAh", "counter_oxidized_pct",
                  "liquid_excess_mAh", "blank_bound_mAh", "loaded_bound_mAh",
                  "difference_of_bounds_mAh"))
    A, C = inventory(25, .1), inventory(45, .1)
    for floor, P, h in ((.05, 80, 0), (.05, 80, 5), (.05, 80, 15),
                        (.05, 80, -20), (.05, 40, 0), (.05, 20, 0), (0, 80, 0)):
        for g in (20, 25, 30, 35, 40, 45, 50):
            eps, q0, q1 = assess(A, C, g / 100, P, h, floor=floor, ceiling=1-floor)
            out.writerow((floor, 1-floor, P, h, g,
                          *(f"{t:.3f}" for t in (eps, q0, q1, q1 - q0))))
    return stream.getvalue()


def observed():
    """Review every series of Figure S1, using its own cycle convention."""
    stream = io.StringIO()
    out = csv.writer(stream, lineterminator="\n")
    out.writerow(("ion", "mM", "blank_cycle", "loaded_cycle",
                  "blank_plot_mAh", "loaded_plot_mAh", "increase_plot_mAh",
                  "nominal_liquid_mAh", "implied_blank_min_mL_at_label_M",
                  "nominal_equal_start_max_mAh"))
    with (HERE / "s1.csv").open() as f:
        data = list(csv.DictReader(f))
    for ion in ("K", "Na", "Li"):
        for mM in (100, 150, 200):
            group = [r for r in data if r["ion"] == ion and int(r["mM"]) == mM]
            if len(group) != 6 or [int(r["booster"]) for r in group] != [0, 0, 1, 1, 1, 1]:
                raise ValueError("Expected two baseline and four loaded points")
            q0, q1 = [float(group[i]["plot_mAh"]) for i in (1, 5)]
            per_mL = inventory(1, mM / 1000)
            out.writerow((ion, mM, group[1]["cycle"], group[5]["cycle"],
                          *(f"{t:.3f}" for t in (q0, q1, q1-q0, 25 * per_mL,
                                                q0 / per_mL, (25+95)/2 * per_mL))))
    return stream.getvalue()


def stress():
    """Worst bounds for the specified analytical uncertainty box.

    At 30%, each term in the minimum is multi-affine in A, C, x, y and
    solid excess. Larger P cannot lower the ceiling. Each term has a
    minimum at a corner. The minimum among all terms and corners is
    therefore exact. At 50% use the upper bound from the unoccupied
    inventory alone, maximized analytically.
    """
    A, C = inventory(25, .10), inventory(45, .10)
    low = min(assess(A*(1+i*.01), C*(1+j*.01), .30+k*.01, 60, h, .50+l*.01)[2]
              for i, j, k, l in product((-1, 1), repeat=4) for h in (-10, 5))
    high = .46 * 1.01 * (A+C) + 10
    return low, high


def plot_stress():
    """Lower readings after overestimating the effect of one marker radius.

    Allow 2.625 source units independently on marker, bottom and top.
    The denominator bound relaxes the dependence on the axis origin.
    This is a geometric stress check only.
    """
    with (HERE / "s1.csv").open() as f:
        baseline = [r for r in csv.DictReader(f) if int(r["cycle"]) == 16]
    result = {}
    for r in baseline:
        y0, y, h, top = (float(r[k]) for k in
                         ("axis_y0", "y_center", "axis_height", "axis_max_mAh"))
        result[r["ion"]] = (y0-y-5.25)*top/(h+5.25)
    return result


def report():
    A, C = inventory(25, .10), inventory(45, .10)
    f, t = fill(A, C), 100
    q = inventory(1, .10) * .90
    balanced, equal = t / q, 2 * t / q - 25
    print(f"Counter starts at {100*f:.2f}% ferricyanide")
    print(f"Blank and loaded swing ceilings {q*25:.3f} and {q*45:.3f} mAh (ample solid)")
    print(f"Maximum excess for a 95% blank and 100 mAh loaded {(45 + .05*25)*q-t:.3f} mAh")
    print(f"Minimum solid swing needed for 100 mAh {t - 25*q:.3f} mAh")
    print(f"Counter volume floors {balanced:.3f} and {equal:.3f} mL")
    print(f"Decrease in volume floor {100 * (1-balanced/equal):.2f}%")
    print(f"Extra potassium at nominal salt {45*.1*(.5-f):.3f} mmol")
    print(f"Ideal counter shift {1000 * R*298.15/F * log(f/(1-f)):.3f} mV")
    low, high = stress()
    print(f"30% ceiling >= {low:.3f} mAh and 50% ceiling <= {high:.3f} mAh under stress")
    for ion, bound in plot_stress().items():
        print(f"{ion} 200 mM geometrical lower bound {bound:.3f} mAh")
    print(f"Negative solid excess erasing 50% exclusion {(25+45)*q/2 - t:.3f} mAh")
    for mass_share in (.70, 1):
        h = .06 * mass_share * 2.968 * 124
        print(f"6% excess with active mass share {mass_share:.2f} is {h:.3f} mAh")
        print(f"Loaded bound at 30% {q*45-h:.3f} mAh")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="replace the two tables")
    args = parser.parse_args()
    for name, contents in (("design.csv", design()), ("readings.csv", observed())):
        path = HERE / name
        if args.write:
            path.write_bytes(contents.encode("ascii"))
        if path.read_bytes() != contents.encode("ascii"):
            raise SystemExit(f"{name} differs")
    report()
