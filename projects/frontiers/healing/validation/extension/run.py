"""Regenerate derived results from the compact profile and reading tables."""
from argparse import ArgumentParser

import controls
import energy
import inventory
import rates
import sequence
from common import check

TABLES = [inventory.geometry, sequence.trajectory, sequence.checks, inventory.windows,
          controls.recovery, rates.rate_bounds, rates.rate_stress, controls.discrimination,
          energy.energy, energy.comparisons, energy.np_target, energy.crossovers, energy.redesign,
          controls.active_fraction, controls.late, controls.nmr, controls.margins, inventory.kim]


def run(write=False):
    return {fn.__name__: check(fn.__name__, fn(), write) for fn in TABLES}


if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    print(run(args.write))
