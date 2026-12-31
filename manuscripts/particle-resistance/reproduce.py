"""Replay the particle-resistance manuscript. See REPRODUCE.md for provenance."""
import argparse
import csv
from fractions import Fraction as Q
from hashlib import sha256
import os
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CHARGE = ROOT / 'projects/charging'
BANK = CHARGE / 'results'
PROOF = HERE.parent / 'contact-band/dispersion'
TABLE = BANK / 'contact_band_amplitudes.csv'
TABLE_HASH = 'f8b73662bffcbe979b7ac6e2aad117131530f012aa9f8bbcb77749bdcbbe46a8'
XLS_HASH = '65f06b9412c54ffc7e993bdbff192d108916930e77ce82456a140f11ca445e6b'

# name, demand d, bound, mode, leaf count, strict upper bound from example
LIMITS = (
    ('four_precise', 4, Q('1519.469'), 'absolute', 68, Q('1519.46944')),
    ('meter_absolute', Q(204, 49), Q('1402.57'), 'absolute', 64, Q('1402.571')),
    ('five_absolute', 5, Q('1005.19'), 'absolute', 71, Q('1005.201')),
    ('four_normalized', 4, 1519, 'normalized', 49, Q('1519.441')),
    ('four_absolute', 4, Q('1519.46'), 'absolute', 60, Q('1519.46944')),
)

TESTS = (
    HERE / 'test_windows.py',
    CHARGE / 'tests/test_contact_matching.py',
    CHARGE / 'tests/test_contact_storage.py',
    CHARGE / 'tests/test_contact_band.py',
    PROOF / 'test_envelope.py',
    PROOF / 'audit/checks.py',
)


def files():
    """Paths for a portable subset. Preserve repository-relative locations."""
    yield HERE / 'reproduce.py'
    yield HERE / 'REPRODUCE.md'
    yield HERE / 'windows.py'
    yield HERE / 'certificates/cases.csv'
    yield from sorted((HERE/'certificates').glob('*.json'))
    yield from TESTS
    yield PROOF / 'envelope.py'
    yield PROOF / 'audit/sturm.py'
    yield PROOF / 'examples.csv'
    for name, *_ in LIMITS:
        yield PROOF / (name + '.json')
    # Several shared CSV helpers have transitive imports from older studies.
    for stem in ('contact_matching', 'contact_storage', 'contact_band', 'contact_phase',
                 'optical_controls', 'optical_relaxation', 'size_response', 'facet_capacity',
                 'channel_order', 'powder_curve', 'area_moment', 'quantiles'):
        yield CHARGE / 'scripts' / (stem + '.py')
    for kind, suffixes in (
        ('matching', ('fits', 'phase', 'noise', 'limits')),
        ('storage', ('cost', 'proof', 'window', 'lags')),
        ('band', ('', '_amplitudes', '_examples', '_strength')),
    ):
        for suffix in suffixes:
            yield BANK / f"contact_{kind}{'_' if kind != 'band' else ''}{suffix}.csv"


def check(ok, detail):
    if not ok:
        raise ValueError(detail)


def check_inputs(workbook):
    # Normalize CRLF from checkouts before hashing this UTF-8 text file.
    check(sha256(TABLE.read_text(encoding='utf-8').encode()).hexdigest() == TABLE_HASH,
          'Wrong normalized input. Restore contact_band_amplitudes.csv.')
    if workbook:
        raw = workbook.read_bytes()
        check(sha256(raw).hexdigest() == XLS_HASH,
              'Wrong workbook. Use the original Niu Supplementary Figure19 XLS without resaving.')
        print('Original workbook SHA-256 verified.')
    else:
        print('Offline replay with the archived rational table. Workbook omitted.')


def check_matching(rows, matching):
    """Evaluate both branches directly as Z, independent of the sZ evaluator."""
    x, ratio, gx, gy, rates = matching.CASES['two']
    x, ratio, gx, gy = map(Q, (x, ratio, gx, gy))
    check(ratio == 5 and min(x, gx, gy) > 0, 'wrong fivefold circuit')
    delta = (20-ratio)*x/19
    target = (Q('.2'), Q('.4'))
    pairs = matching.matching(target, list(map(Q, rates.split())), delta)
    seen = set()
    for f, a, b in rows:
        for arm, (value, gain) in enumerate(((a, gx), (b, gy))):
            impedances = []
            for index, modes in enumerate(pairs):
                r = (ratio*x if arm else x) - index*delta
                check(r > 0 and len(modes) == 2 and all(min(z) > 0 for z in modes),
                      'nonpassive circuit')
                re = r + sum(w*t/(t*t+f*f) for t, w in modes)
                im = -1/f - sum(w*f/(t*t+f*f) for t, w in modes)
                amp2 = gain**2/(f*f*(re**2 + im**2))
                check(max(0, value-Q('.05'))**2 < amp2 < (value+Q('.05'))**2,
                      f'optical mismatch in arm {arm} at {f} Hz')
                impedances.append((re, im))
            if f in target:
                check(impedances[0] == impedances[1], 'complex mismatch')
                seen.add((f, arm))
    check(len(seen) == 4 and (ratio*x-delta)/(x-delta) == 20, 'mislabelled example')
    print('5x and 20x both fit 32 amplitudes at 5% of peak.')
    print('Exact complex agreement at 0.2 and 0.4 Hz in both states.')


def check_storage():
    with (BANK / 'contact_storage_cost.csv').open() as f:
        five, = (r for r in csv.DictReader(f) if Q(r['allowance']) == Q('.05'))
    lo, hi = (1+Q(five[k]) for k in ('W_excluded', 'W_feasible'))
    check(lo == Q('7.2169745') and lo < hi < Q('7.2169747'), 'optical-only bounds')
    print(f'20x or higher, optical data alone. P > {float(lo)}, example P = {float(hi)}.')
    with (BANK / 'contact_band.csv').open() as f:
        endpoints = {Q(r['X_over_Y']) for r in csv.DictReader(f)
                     if (r['L_Hz'], r['H_Hz'], r['rate_limit_Hz'], r['alpha_Hz']) ==
                     ('1/1000', '10', '10', '0') and Q(r['bound']) == Q('7.15')}
    check(endpoints == {0, Q(1, 20)}, 'finite-frequency bound')
    print('20x or higher, rates <= 10 Hz. J(10)/J(0.001) > 7.15.')


def check_dispersion(rows, workbook):
    import envelope
    import sturm
    data = sturm.amplitudes(workbook)
    check(rows == envelope.DATA and data == {
        (arm, f): y for f, x1, x2 in rows for arm, y in [('X', x1), ('Y', x2)]
    }, 'inconsistent normalized data')
    if workbook:
        print('Two source readers matched all 32 entries.')
    examples = {d: (P, p, obs) for d, P, p, obs in envelope.examples()}
    count = 0
    for name, d, lower, mode, leaves, upper in LIMITS:
        tree = PROOF / (name + '.json')
        a, b, c, stats = envelope.read(tree)
        claim = (d, mode, lower, leaves)
        check((a, c, b, stats['leaves']) == claim, f'Bernstein result for {name}')
        check(sturm.verify(tree, data)[:4] == claim, f'Sturm result for {name}')
        P, p, observed = examples[d]
        feasible = P if mode == 'absolute' else p
        check(lower < feasible < upper and observed < d, f'failed example for {name}')
        if name == 'meter_absolute':
            check(d*Q(49, 51) == 4, '2% meter conversion')
        count += leaves
        quantity = 'P' if mode == 'absolute' else 'P/J(0.001)'
        print(f'{name}  d <= {d}  {quantity} > {float(lower)}  '
              f'example {float(feasible):.10f}  boxes {leaves}', flush=True)
    print(f'Bernstein and Sturm checks agree on {count} boxes across {len(LIMITS)} trees.')


def run(workbook, tests):
    check_inputs(workbook)
    sys.path[:0] = [str(CHARGE / 'scripts'), str(PROOF), str(PROOF / 'audit')]
    import contact_band as band
    import contact_matching as matching
    import contact_storage as storage
    if workbook:
        band.source(workbook)
    rows = band.amplitudes()
    matching.verify(matching.demonstrate(rows))
    check_matching(rows, matching)
    storage.verify({**storage.storage(rows), **storage.window(rows)})
    band.verify()
    check_storage()
    check_dispersion(rows, workbook)
    import windows
    windows.replay()
    if tests:
        env = os.environ.copy()
        env.pop('NIU_WORKBOOK', None)
        if workbook:
            env['NIU_WORKBOOK'] = str(workbook.resolve())
        for path in TESTS:
            print('Testing', path.name, flush=True)
            subprocess.run([sys.executable, '-B', str(path)], check=True, cwd=path.parent, env=env)
    print('PASS. Model and certificate replay complete.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workbook', type=Path, help='also compare original S19 workbook with xlrd')
    parser.add_argument('--tests', action='store_true', help='also run five related test suites')
    parser.add_argument('--files', action='store_true', help='only list portable replay files')
    args = parser.parse_args()
    if args.files:
        for path in files():
            print(path.relative_to(ROOT).as_posix())
    else:
        if not __debug__:
            parser.error('Run with assertions enabled. Remove -O or PYTHONOPTIMIZE.')
        try:
            run(args.workbook, args.tests)
        except ModuleNotFoundError as exc:
            if exc.name != 'xlrd':
                raise
            parser.error('Use xlrd==2.0.1 for workbook replay or omit --workbook for offline replay.')
