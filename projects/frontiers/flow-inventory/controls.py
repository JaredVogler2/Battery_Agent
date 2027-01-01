"""Charge-equivalent starting conditions for the 52.5 mL experiment.

The comparator for every row is the conventional 50% / 50% fill, at
the SAME volume. Derived initial voltages assume ideal activities at 298 K.
"""
from dataclasses import replace
import argparse
import csv
import io
from math import log
from pathlib import Path
from fixture import A, PILOT, Q, range_row
from inventory import F, R

V = 52.5


def same_fill_slacks(v, f):
    c = .99*Q*v
    return (c*(f-.06)-1.01*A*(.96-f),
            (.99*A+c)*(.94-f)-117.5,
            98-.46*1.01*(A+Q*v))


def best_common(v):
    """Equalize the two increasing-in-volume constraints over common fraction f."""
    c = .99*Q*v
    f = (.06*c + .96*1.01*A + .94*(.99*A+c) - 117.5)/(2*c+2*A)
    return f, same_fill_slacks(v, f)


def optimum():
    """Bisection at equality with the decreasing comparator margin."""
    a, b = 50, 55
    for _ in range(60):
        v = (a+b)/2
        _, margins = best_common(v)
        if margins[0] < margins[-1]:
            a = v
        else:
            b = v
    f, margins = best_common(b)
    return b, f, min(margins)


def volume_window(f=.361, radius=1):
    """Nominal mL interval for equal fill, for the stated pilot and small errors.

    Returns an inclusive lower and an exclusive upper bound. Check all
    inequalities at the proposed design, including those inactive here.
    """
    if not (.30 <= f <= .40 and 0 <= radius <= 2):
        raise ValueError('Use only in the local study domain')
    low = max((1.01*A*(.96-f)+radius)/((f-.06)*.99*Q),
              (117.5+radius)/(.99*Q*(.94-f))-25,
              (100+2+radius-60)/(.99*Q*(f-.06))-25,
              100/(.90*.99*Q))
    high = (98-radius)/(.46*1.01*Q)-25
    return (low, high) if low < high else None


def cases():
    v, f, _ = optimum()
    equal = (.5*25+.295*V)/(25+V)
    alt = .5-(.5-.295)*V/25
    return [('reference', V, .5, .5), ('fixed_working', V, .5, .295),
            ('common_exact', V, equal, equal), ('fixed_counter', V, alt, .50),
            ('common_rounded', V, .361, .361), ('common_optimum', v, f, f)]


def rows():
    for label, v, x, y in cases():
        z = A*(x-.05)+Q*v*(y-.05)
        mv = 1000 * R*298.15/F * log((x/(1-x))/(y/(1-y)))
        spec = replace(PILOT, x=x)
        for r in (0, 1):
            bounds = range_row(v, y, r, spec)
            yield dict(setting=label, V_mL=v, working=x, counter=y, z_mAh=z,
                       reduced_vs_half_mAh=(.5-x)*A+(.5-y)*Q*v, initial_work_minus_counter_mV=mv,
                       extra_mAh=r, min_blank_fraction=bounds['min_blank_fraction'],
                       min_loaded_ceiling=bounds['min_loaded_ceiling'],
                       comparator_max=bounds['high_50_bound'])


def render():
    data = list(rows())
    out = io.StringIO()
    w = csv.DictWriter(out, fieldnames=data[0], lineterminator='\n')
    w.writeheader()
    for row in data:
        w.writerow({k: v if isinstance(v, str) else f'{v:.10g}' for k, v in row.items()})
    return out.getvalue()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    path = Path(__file__).resolve().parent / 'controls.csv'
    data = render().encode('ascii')
    if parser.parse_args().write:
        path.write_bytes(data)
    if path.read_bytes() != data:
        raise ValueError('Regenerate controls.csv')
    print('Best equal-fill design (mL, fraction, mAh)', optimum())
    print('Rounded design margins', same_fill_slacks(V, .361))
    print('Common 36.1% volume interval with 1 mAh residual', volume_window())
