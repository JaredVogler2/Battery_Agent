"""One-sided isotope test for a stop-and-drain electrode fixture.

Input rows contain simultaneous bounds, not standard errors. All quantities are
per host formula unit. Examples are invented instrument challenges. A result
labelled above_threshold is conditional on external checks in hardware.md.
"""

import argparse
import csv
from math import isfinite
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def evaluate(case, goal, d, c, metal_rel, e, e_rel, natural, pulse, specimen, abs_error,
             replacement, hidden, threshold):
    """Tight lower bound on retained host metal given independent input intervals."""
    inputs = (d, c, e, natural, pulse, specimen, metal_rel, e_rel,
              abs_error, replacement, hidden, threshold)
    if not all(isfinite(x) and x >= 0 for x in inputs):
        raise ValueError('inputs must be finite and nonnegative')
    if e <= 0 or metal_rel >= 1 or e_rel >= 1 or not 0 < replacement <= 1:
        raise ValueError('invalid charge, precision or exchange fraction')
    if not (abs_error <= min(natural, specimen) and
            max(pulse, specimen) + abs_error <= 1 and
            pulse - natural > 2*abs_error):
        raise ValueError('invalid or overlapping reference intervals')
    if specimen + abs_error < natural - abs_error or specimen - abs_error > pulse + abs_error:
        raise ValueError('sample isotope fraction inconsistent with the two references')
    # Worst end of gamma = (sample-base)/(pulse-base). It increases in
    # sample and decreases in each reference while base <= sample <= pulse.
    gamma = min(1., (specimen-natural+2*abs_error)/(pulse-natural))
    # Isotope from solid exchange is counted against us. Do not let a large
    # isotope signal imply more mobile metal than the entire specimen.
    solid_d = d*(1-metal_rel)*max(0., 1-gamma/replacement)
    delta_lower = solid_d - c*(1+metal_rel) - hidden
    if goal == 'excess':
        # Interpretable ratio requires nonnegative physical host transfer.
        statistic = 2*max(0., delta_lower)/(e*(1+e_rel))-1
    elif goal == 'return':
        statistic = delta_lower
    else:
        raise ValueError('goal must be excess or return')
    return dict(case=case, goal=goal, max_label_fraction=gamma,
                max_label_M_per_formula=d*(1+metal_rel)*gamma,
                min_metal_change=delta_lower, min_statistic=statistic, threshold=threshold,
                above_threshold=statistic >= threshold)


def read_examples(filename):
    with Path(filename).open() as f:
        for row in csv.DictReader(f):
            yield evaluate(**{k: v if k in ('case','goal') else float(v)
                              for k, v in row.items()})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', nargs='?', type=Path, default=ROOT/'simulated_inputs.csv')
    for result in read_examples(parser.parse_args().input):
        print(result)
