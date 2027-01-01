"""Find a counter volume and fill separating two test conditions.

Constants and assumptions in ROBUST.md. The residual radius applies to
unassigned oxidized equivalents, not to cell performance.
"""
from itertools import product
from math import isfinite
from pathlib import Path
import argparse
import csv
import io

from inventory import inventory
from robust import Spec, minimum, allowed

PILOT = Spec(excess_max=15.5, offset=2, blank_fraction=1)
A = inventory(25, .1)
Q = inventory(1, .1)
B = .46*1.01*A
D = 100 + 2 + 15.5 - .44*.99*A


def margins(v, y):
    """Three necessary inequalities, also sufficient at the optimum."""
    c = .99*Q*v
    return c*(y-.06)-B, c*(.94-y)-D, 98-B-.46*1.01*Q*v


def optimal():
    """Unique intersection of the increasing and decreasing limiting margins."""
    c = (98+(D-B)/2)/(.44+.46*1.01/.99)
    radius = .44*c - (B+D)/2
    return c/(.99*Q), .06+(B+radius)/c, radius


def check_corners(volume, y, radius, s=PILOT, min_excess=0):
    """Evaluate the original accessible-interval inequalities at every corner.

    P = its lower limit suffices for the minimum loaded bound. For the upper
    comparator bound, the unfilled-charge term holds even at arbitrarily high P.
    """
    if radius < 0 or min_excess > s.excess_max or not (isfinite(radius) and isfinite(min_excess)):
        raise ValueError('Check the allowances')
    a0 = inventory(s.working_mL, s.molarity)
    c0 = inventory(volume, s.molarity)
    if not s.low+s.fraction_error-1e-15 <= y <= s.high-s.fraction_error+1e-15:
        raise ValueError('Counter fill would be outside the guard limits')
    for i, j, k, w, g, o, h in product((-1, 1), repeat=7):
        a1 = a0*(1+i*s.inventory_error)
        c1 = c0*(1+j*s.inventory_error)
        a, b = (s.high-s.low)*a1, (s.high-s.low)*c1
        x1 = s.x+k*s.fraction_error
        y1 = y+w*s.fraction_error
        excess = min_excess if h < 0 else s.excess_max
        z = a1*(x1-s.low)+c1*(y1-s.low)+g*radius
        z1 = z+o*s.offset
        if not (0 <= z <= a+b and 0 <= z1 <= a+b):
            raise ValueError('The assumed perturbation exceeds liquid inventory')
        total = z1+s.solid_min
        working = a+s.solid_min-excess
        blank = min(a, z)-max(0, z-b)
        loaded = min(working, total)-max(0, total-b)
        if loaded < 0:
            raise ValueError('No recurring cycle fits this corner')
        yield dict(A=a1, C=c1, x=x1, y=y1, shift=g*radius, offset=o*s.offset, h=excess,
                   blank_ceiling=blank, full_blank=a, loaded_at_min_P=loaded,
                   comparator_upper=working+b-total)


def range_row(v, y, r, s=PILOT, min_excess=0):
    a = list(check_corners(v, y, r, s, min_excess))
    from dataclasses import replace
    b = list(check_corners(v, .5, r, replace(s, x=.5), min_excess))
    return dict(volume_mL=v, counter_fraction=y, extra_radius_mAh=r, h_min=min_excess,
                h_max=s.excess_max, min_P=s.solid_min, offset_limit=s.offset,
                min_blank_fraction=min(row['blank_ceiling']/row['full_blank'] for row in a),
                min_loaded_ceiling=min(row['loaded_at_min_P'] for row in a),
                high_50_bound=max(row['comparator_upper'] for row in b),
                high_50_corner_at_min_P=max(row['loaded_at_min_P'] for row in b))


def table():
    from dataclasses import replace
    v, y, r = optimal()
    rows = [range_row(v, y, r)]
    rows += [range_row(52.5, .295, m) for m in (0, 1, min(margins(52.5, .295)), 2)]
    rows += [range_row(52.5, .295, 0, PILOT, -5),
             range_row(52.5, .295, 0, replace(PILOT, excess_max=22.1)),
             range_row(52.5, .295, 0, replace(PILOT, solid_min=50)),
             range_row(52.5, .295, 0, replace(PILOT, offset=5))]
    out = io.StringIO()
    w = csv.DictWriter(out, fieldnames=rows[0], lineterminator='\n')
    w.writeheader()
    for row in rows:
        w.writerow({key: f'{value:.10g}' for key, value in row.items()})
    return out.getvalue()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    path = Path(__file__).resolve().parent / 'fixture.csv'
    raw = table().encode('ascii')
    if args.write:
        path.write_bytes(raw)
    if path.read_bytes() != raw:
        raise ValueError('Stale fixture table')
    v, y, radius = optimal()
    print('Optimum (mL, fraction, mAh)', v, y, radius)
    print('Rounded design margins', margins(52.5, .295))
    print('Fill interval at 52.5 mL', allowed(52.5, PILOT))
    print('Counter volume floors', minimum(PILOT), minimum(PILOT, .5))
