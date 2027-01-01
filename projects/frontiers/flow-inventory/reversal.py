"""Finite-flow guard and before-discharge checks for the two F22 designs."""
from dataclasses import replace
import argparse
import csv
import io
from math import isfinite, log
from pathlib import Path

from inventory import F, R
from fixture import A, Q, PILOT, range_row

FILL = .361
T = 100
EXTRA = 1
DRIFT = EXTRA + PILOT.offset
TIGHT = replace(PILOT, x=FILL, low=.066, high=.934)
MEAN = replace(PILOT, x=FILL)
DESIGNS = ((52.5, MEAN), (55, TIGHT))


def conversion(current_mA, mol_L, flow_mL_min):
    """Fraction converted in one pass at steady, one-electron Faradaic current."""
    if not all(isfinite(x) for x in (current_mA, mol_L, flow_mL_min)) or min(mol_L, flow_mL_min) <= 0:
        raise ValueError('Check current, concentration and flow')
    return abs(current_mA) * 60 / (F * mol_L * flow_mL_min)


def interval(s):
    """Nominal volume interval for the two fixed common-fill specifications."""
    if s not in (MEAN, TIGHT):
        raise ValueError('Only the two pilot windows are implemented')
    lo, hi = s.low, s.high
    e = s.fraction_error
    initial = FILL-lo-e
    empty = hi-FILL-e
    lower = max(
        # Preserve the entire blank (limiting low- and high-oxidation cases).
        (1.01*A*(hi-FILL+e)+EXTRA) / (.99*Q*initial),
        (1.01*A*(FILL+e-lo)+EXTRA) / (.99*Q*empty),
        # Loaded run needs oxidized and unoxidized equivalents, and counter span.
        (T-s.solid_min+DRIFT)/(.99*Q*initial)-25,
        (T+s.excess_max+DRIFT)/(.99*Q*empty)-25,
        T/(.99*Q*(hi-lo)))
    upper = (T-DRIFT)/(1.01*Q*(hi-.5+e))-25
    return lower, upper


def minimum_gradient(v, s, h=0, extreme=True):
    """Least restrictive, attainable threshold in the charge-only model."""
    if (v, s) not in DESIGNS or not 0 <= h <= s.excess_max:
        raise ValueError('Outside the tested protocols')
    scale = 1+s.inventory_error if extreme else 1
    a, c = A*scale, Q*v*scale
    f = FILL-s.fraction_error if extreme else FILL
    net = -DRIFT if extreme else 0
    extra = T+h+net-c*(s.high-f)
    if extra <= 0:
        raise ValueError('Monotonicity of the bound needs rechecking')
    xh = f+extra/a
    yh = s.high-T/c
    # Construct an inventory witness with P=80, actual solid at its high
    # endpoint, y_L=u and final solid at its recurring low endpoint.
    xl = xh-(T-80+h)/a
    if not (s.low <= xl <= xh <= s.high and s.low <= yh <= s.high):
        raise ValueError('Witness outside the allowed window')
    voltage = R*298.15/F * log(xh*(1-yh)/(yh*(1-xh)))
    return dict(x_limit=xh, y_limit=yh, min_gradient=xh-yh, ideal_mV=1000*voltage,
                witness_x_low=xl, witness_y_low=s.high)


def ceiling(v, s, gradient_max):
    """Upper bound on charge in mAh for a measured upper gradient, including error.

    Applies only to the rounded common-fill protocols with h >= 0.
    """
    if (v, s) not in DESIGNS or not 0 <= gradient_max <= s.high-s.low:
        raise ValueError('Check the volume, protocol and nonnegative gradient limit')
    c = 1.01*Q*v
    return min(c*(s.high-s.low),
               max(c*(s.high-FILL+s.fraction_error+(a*gradient_max+DRIFT)/(a+c))
                   for a in (.99*A, 1.01*A)))


def rows():
    for v, s in (DESIGNS[0], (52.5, TIGHT), DESIGNS[1]):
        for h in (15.5, 18):
            out = range_row(v, FILL, EXTRA, replace(s, excess_max=h))
            yield dict(counter_mL=v, low=s.low, high=s.high, h_max=h,
                       full_nominal_blank=A*(s.high-s.low),
                       min_blank_fraction=out['min_blank_fraction'],
                       min_loaded_ceiling=out['min_loaded_ceiling'],
                       max_reference_bound=out['high_50_bound'],
                       reduced_vs_half=(.5-FILL)*Q*(25+v),
                       partner_counter_at_half_working=(FILL*(25+v)-12.5)/v,
                       working_span_min=.99*A*(s.high-s.low)+s.solid_min-h)


def thresholds():
    for v, s in DESIGNS:
        for h in (0, 15.5):
            for extreme in (False, True):
                yield dict(counter_mL=v, low=s.low, high=s.high, h_lower=h,
                           assumptions='full_box' if extreme else 'nominal',
                           **minimum_gradient(v, s, h, extreme))


def render(rows):
    rows = list(rows)
    out = io.StringIO()
    w = csv.DictWriter(out, fieldnames=rows[0], lineterminator='\n')
    w.writeheader()
    for row in rows:
        w.writerow({k: x if isinstance(x, str) else f'{x:.11g}' for k, x in row.items()})
    return out.getvalue()


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--write', action='store_true')
    p.add_argument('--gradient-upper', type=float, help='upper bound on working minus counter fraction')
    args = p.parse_args()
    for filename, cases in [('flow.csv', rows()), ('reversal.csv', thresholds())]:
        path = Path(__file__).with_name(filename)
        data = render(cases).encode('ascii')
        if args.write:
            path.write_bytes(data)
        if path.read_bytes() != data:
            raise ValueError(f'Stale {filename}')
    print('Fraction converted at 50 mA, 0.099 M and 20 mL/min', conversion(50, .099, 20))
    for v, s in DESIGNS:
        print('Mean fraction guard', (s.low, s.high), 'nominal mL interval [lo, hi)', interval(s))
        print('Required minimum working minus counter fraction', minimum_gradient(v, s)['min_gradient'])
        if args.gradient_upper is not None:
            print('Upper charge bound in mAh', ceiling(v, s, args.gradient_upper))
