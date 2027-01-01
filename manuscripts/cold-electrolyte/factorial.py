"""What parts of the −20 °C ranking reversal survive averaging over fit draws?

Freeze the source-selected readings and exclusions. Change the survivor lists
at −20, −10 and 0 °C, the only setpoints changed by D3 in the 50% LiFSI pair.
Apply the same deterministic inverse-temperature regression in all 12 cases.
"""
import argparse
import csv
from functools import lru_cache
from fractions import Fraction as Q
from itertools import product
from math import fsum, log10
from statistics import mean

from audit import HERE, encode, readings, require

PAIR = ('Y053', 'Y058')


@lru_cache(None)
def projection(temps):
    """Return exact least-squares weights at −20 for each observed setpoint.

    q = 1000/T − 1000/253.15 and the fitted value at q=0 is the intercept.
    Gram-Schmidt on the three columns retains their value at q=0 in slot −1.
    """
    require(len(set(temps)) == len(temps) >= 3, 'Unique setpoints required')
    q = [Q(100000, 27315+100*t)-Q(100000, 25315) for t in temps]+[Q(0)]
    basis = []
    dot = lambda a, b: sum(x*y for x, y in zip(a[:-1], b[:-1], strict=True))
    for power in range(3):
        v = [x**power for x in q]
        for b in basis:
            slope = dot(v, b)/dot(b, b)
            v = [x-slope*y for x, y in zip(v, b, strict=True)]
        basis.append(v)
    w = tuple(sum(b[-1]*b[j]/dot(b, b) for b in basis) for j in range(len(temps)))
    require(sum(w)==1 and all(sum(x*y**i for x, y in zip(w, q[:-1])) == 0 for i in (1, 2)),
            'Polynomial reproduction failed')
    return w


def fit(values):
    """Antilog of expected fitted log10 conductivity, conditional on retained data."""
    temps = tuple(sorted(t for t in values if values[t]))
    weights = projection(temps)
    return 10**fsum(float(w)*mean(map(log10, values[t])) for w, t in zip(weights, temps))


def options():
    rows = {c.trace: c for c in readings()[0]['Y'] if c.recipe in PAIR}
    data = {key: {} for key in PAIR}
    with (HERE/'d3.csv').open() as f:
        for r in csv.DictReader(f):
            rid, t = r['recipe'], int(r['temperature_C'])
            if rid not in PAIR:
                continue
            raw = [c.k[t] for c in rows.values() if c.recipe == rid]
            v = r['reduced_traces'].split()
            peer = [item for item in v if item not in r['peer_exclusions'].split()]
            final = r['final_traces'].split()
            require(set(final) <= set(peer) <= set(v), 'Exclusion order')
            require(len(raw) == 6 and len(v) == (0 if t == -30 else 3), 'Unexpected sample')
            if t > 0 or rid == PAIR[1]:
                require(v == peer == final, 'Other setpoints changed')
            data[rid][t] = dict(original=raw, **{
                k: [rows[i].k[t] for i in ids] for k, ids in
                [('selected', v), ('peer', peer), ('final', final)]})
    return data


def contrasts():
    a, b = options().values()
    for choice in product(('selected', 'peer', 'final'), ('selected', 'peer'), ('selected', 'peer')):
        steps = dict(zip((-20, -10, 0), choice))
        def select(by_temp):
            return {t: d[steps.get(t, 'selected')] for t, d in by_temp.items() if t >= -20}
        va, vb = select(a), select(b)
        x, y = map(fit, (va, vb))
        yield dict(at_minus20=choice[0], at_minus10=choice[1], at_zero=choice[2],
                   n_A_minus20=len(va[-20]), n_A_minus10=len(va[-10]), n_A_zero=len(va[0]),
                   Y053_mS_cm=f'{x:.9f}', Y058_mS_cm=f'{y:.9f}',
                   A_minus_B=f'{x-y:.9f}', higher='Y053' if x > y else 'Y058')


def verify(write=False):
    path = HERE/'factorial.csv'
    raw = encode(contrasts()).encode('ascii')
    if write:
        path.write_bytes(raw)
    require(raw == path.read_bytes(), 'Stale temperature contrasts')
    print('Checked all 12 conditional regressions for the 50 mol% LiFSI pair.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    verify(parser.parse_args().write)
