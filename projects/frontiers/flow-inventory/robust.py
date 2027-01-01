"""Counter settings allowing both targets under bounded inventory error.

All figures refer to capacity ceilings in a closed one-electron inventory.
The optional signed offset is a change in total oxidized charge between
measurements, not permission for changing active inventories within a run.
"""
import argparse
import csv
import io
import math
from itertools import product
from pathlib import Path
from dataclasses import dataclass, replace

from inventory import inventory

HERE = Path(__file__).resolve().parent


@dataclass(frozen=True)
class Spec:
    # All capacities and offsets in mAh, fractions on [0,1].
    working_mL: float = 25
    molarity: float = .1
    target: float = 100
    blank_fraction: float = .95
    low: float = .05
    high: float = .95
    x: float = .50
    inventory_error: float = .01
    fraction_error: float = .01
    solid_min: float = 60
    excess_max: float = 5
    offset: float = 0

    def __post_init__(self):
        if not all(math.isfinite(v) for v in vars(self).values()):
            raise ValueError("Nonfinite design parameter")
        if not (0 < self.working_mL and 0 < self.molarity and self.target > 0
                and 0 <= self.low < self.high <= 1 and 0 < self.blank_fraction <= 1
                and 0 <= self.inventory_error < 1 and self.fraction_error >= 0
                and self.low + self.fraction_error - 1e-15 <= self.x <= self.high - self.fraction_error + 1e-15
                and self.offset >= 0 and self.solid_min >= max(self.excess_max, 0)):
            raise ValueError("Check fill fractions, charge windows and uncertainty limits")


def allowed(volume, s=Spec()):
    """Closed interval of nominal counter oxidation fractions, or None.

    For each corner impose both blank and loaded targets. Both bounds
    on z are converted to inequalities in the single fill variable y.
    Taking the intersection is exact for this independent uncertainty box.
    """
    A0 = inventory(s.working_mL, s.molarity)
    C0 = inventory(volume, s.molarity)
    lo, hi = s.low + s.fraction_error, s.high - s.fraction_error
    for i, j, k in product((-1, 1), repeat=3):
        A, C = A0*(1+i*s.inventory_error), C0*(1+j*s.inventory_error)
        a, b = (s.high-s.low)*A, (s.high-s.low)*C
        x = s.x + k*s.fraction_error
        B, T = s.blank_fraction*a, s.target
        if B > min(a, b) or T > min(a+s.solid_min-s.excess_max, b):
            return None
        zlo = max(B, T-s.solid_min+s.offset, s.offset)
        zhi = a+b - max(B, T+s.excess_max+s.offset, s.offset)
        lo = max(lo, s.low + (zlo-A*(x-s.low))/C + s.fraction_error)
        hi = min(hi, s.low + (zhi-A*(x-s.low))/C - s.fraction_error)
    if lo > hi and abs(lo-hi) < 1e-15:
        return ((lo+hi)/2,)*2
    return (lo, hi) if lo <= hi else None


def minimum(s=Spec(), fixed=None):
    """Smallest inventory-compatible nominal counter volume in mL."""
    def feasible(v):
        pair = allowed(v, s)
        return pair is not None and (fixed is None or pair[0] <= fixed <= pair[1])

    # Extra liquid at an admissible starting fraction increases both the
    # filled and unfilled counter charge. Feasibility cannot decrease.
    left, right = 0, s.working_mL
    for _ in range(40):
        if feasible(right):
            break
        right *= 2
    else:
        raise ValueError('No feasible counter within search bounds')
    for _ in range(70):
        mid = (left+right)/2
        if feasible(mid):
            right = mid
        else:
            left = mid
    return right


def table():
    s0 = Spec()
    out = io.StringIO()
    w = csv.writer(out, lineterminator='\n')
    w.writerow(('excess_max_mAh', 'between_run_offset_mAh', 'blank_fraction',
                'minimum_mL', 'minimum_mL_at_50_pct', 'reduction_pct',
                'min_counter_pct_at_45mL', 'max_counter_pct_at_45mL',
                'min_counter_pct_at_55mL', 'max_counter_pct_at_55mL'))
    for excess, loss, blank in product((0, 5, 10, 15, 20, 22.1), (0, 2), (.95, 1.0)):
        s = replace(s0, excess_max=excess, offset=loss, blank_fraction=blank)
        row = [excess, loss, blank]
        try:
            v, reference = minimum(s), minimum(s, fixed=.5)
            row.extend(f'{x:.6f}' for x in (v, reference, 100*(1-v/reference)))
        except ValueError:
            row.extend(['']*3)
        for v in (45, 55):
            interval = allowed(v, s)
            row.extend([f'{100*x:.6f}' for x in interval] if interval else ['', ''])
        w.writerow(row)
    return out.getvalue()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    path = HERE / 'tolerances.csv'
    data = table().encode('ascii')
    if args.write:
        path.write_bytes(data)
    if path.read_bytes() != data:
        raise ValueError('Regenerate tolerances.csv')
    print('Nominal counter fraction interval at 45 mL', allowed(45))
    print('Counter volume floor with free or fixed 50% fill', minimum(), minimum(fixed=.50))
