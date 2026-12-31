"""Recheck alternative finite windows and optical errors with two rational codes.

The header parameters are pinned here, independently of the certificate files.
The data, the orders of the variables and the signs of the four optical
comparisons are unchanged. Run without -O on Python >= 3.11.
"""
import csv
from fractions import Fraction as Q
from importlib.util import spec_from_file_location, module_from_spec
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE.parent/'contact-band/dispersion'
BANK = HERE/'certificates'
# L and the optical allowance in thousandths, endpoint uncertainty in percent,
# excluded ceiling (None denotes an example only), feasible upper bound.
EXPECT = [
    (10, 40, 0, '2147.64', '2147.66'),
    (10, 50, 0, '1513.59', '1513.61'),
    (10, 60, 0, '1002.53', '1002.55'),
    (10, 75, 0, '395.63', '395.65'),
    (10, 50, 2, '1397.35', '1397.37'),
    (50, 50, 0, '1383.71', '1383.73'),
    (50, 50, 2, '1285.38', '1285.40'),
    (100, 50, 0, None, '1083.92'),
    (50, 75, 0, None, '335.12'),
]


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def fresh(path):
    # Each case has independent frequency lists, caches and denominator.
    spec = spec_from_file_location(path.stem, path)
    target = module_from_spec(spec)
    spec.loader.exec_module(target)
    return target


def setup(low, err):
    b = fresh(BASE/'envelope.py')
    b.L, b.E = low, err
    b.FREQS = tuple(sorted({b.DATA[k][0] for _, k in b.OBS} | {b.DATA[1][0], low, b.H}))
    b.DEN = b.poly()
    b.QUOTIENT = {f: b.poly(f) for f in b.FREQS}
    s = fresh(BASE/'audit/sturm.py')
    s.L, s.E = low, err
    s.FREQ = tuple(sorted({low, s.H, s.REF, *(f for _, f in s.AXES)}))
    s.N = 2*len(s.FREQ)
    require(s.FREQ == b.FREQS and s.H == 10, 'pole list')
    return b, s


def evaluate(data, low, err, ratio, rx, gx, gy, modes):
    """Use physical impedance directly. No roots or rounding in feasibility."""
    require(min(low, err, ratio, rx, gx, gy, *(x for pair in modes for x in pair)) > 0, 'sign')
    def j(f):
        return 1 + sum(m*f*f/(a*a+f*f) for a, m in modes)
    for (arm, f), target in data.items():
        gain, r = (gx, rx) if arm == 'X' else (gy, ratio*rx)
        real = r + sum(m*a/(a*a+f*f) for a, m in modes)
        square = gain**2/((f*real)**2+j(f)**2)
        require(max(0, target-err)**2 < square < (target+err)**2, (arm, f))
    return 1+sum(m for _, m in modes), j(Q(10))/j(low)


def cases():
    with (BANK/'cases.csv').open() as stream:
        for row, (l, e, pct, bound, upper) in zip(csv.DictReader(stream), EXPECT, strict=True):
            name = f'L{l}_e{e}'+('_meter' if pct else '')
            d = Q(4*(100+pct), 100-pct)
            low, err = Q(l, 1000), Q(e, 1000)
            require((row['name'], Q(row['L_Hz']), Q(row['tolerance']), Q(row['d_max']),
                     row['lower'], row['upper']) == (name, low, err, d, bound or '', upper),
                    ('case', name))
            yield row, low, err, d, Q(bound) if bound else None, Q(upper)


def replay():
    count = 0
    for row, low, err, d, bound, upper in cases():
        name = row['name']
        b, s = setup(low, err)
        data = s.amplitudes()
        require(data == {(arm, f): v for f, x, y in b.DATA
                         for arm, v in [('X', x), ('Y', y)]}, 'data')
        values = tuple(Q(row[k]) for k in ('RX', 'gX', 'gY', 'rate1', 'mass1', 'rate2', 'mass2'))
        rx, gx, gy, a, m, t, n = values
        p, dr = evaluate(data, low, err, 20, rx, gx, gy, [(a, m), (t, n)])
        d0, p0, _, dr0 = b.witness(dict(enumerate([d, *values])))
        require((d, p, dr) == (d0, p0, dr0) and dr < d and p < upper, name)
        note = 'feasibility only'
        if bound:
            path = BANK/(name+'.json')
            db, lb, mode, stats = b.read(path)
            both = (d, 'absolute', bound, stats['leaves'], stats['depth'])
            require((db, mode, lb) == both[:3] and bound < p, name)
            require(s.verify(path, data)[:5] == both, name)
            count += stats['leaves']
            note = f"excluded <= {float(bound):.2f}, {stats['leaves']} boxes"
        print(f'{name}  P={float(p):.8f}  d={float(dr):.8f}  {note}', flush=True)
    # This fivefold fit is separate from the matched two-pole comparison.
    for low in map(Q, ('.001', '.01', '.05', '.1')):
        p, dr = evaluate(data, low, Q('.03'), 5, Q('10.482'), Q('1.019'), Q('1.183'),
                         [(Q('.187'), Q('.763'))])
        require(p == Q('1.763') and dr < 4, '5x comparator')
    # Verify the ten-percent one-pole example also passes the new windows.
    for low in map(Q, ('.01', '.05')):
        p, dr = evaluate(data, low, Q('.10'), 20, Q('4.425110505362'),
                         Q('.919365371464'), Q('1.50491492954'),
                         [(Q('.376344946008'), Q('1.780782135951'))])
        require(p == Q('2.780782135951') and dr < 4, '10 percent example')
    print(f'Two arithmetic paths agree on {count} additional boxes. '
          'Fivefold control and 10% sensitivity example passed.')


if __name__ == '__main__':
    replay()
