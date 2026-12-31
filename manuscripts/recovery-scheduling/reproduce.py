"""Recheck lithium-sulfur recovery scheduling from the archived inputs, offline."""
import argparse
import csv
from dataclasses import replace
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
import re
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
V = ROOT / 'projects/frontiers/adaptive/validation'
C = V / 'cohort'
PILOT = C / 'pilot'
CLOCK = C / 'span/clock'
AUDIT = ROOT / 'research/novelty'
TESTS = {
    C / 'pathcheck/test_pathcheck.py': 7,
    C / 'span/lower/test_lower.py': 4,
    CLOCK / 'test_clock.py': 8,
    CLOCK / 'general/test_general.py': 3,
    HERE / 'test_serial.py': 6,
}
HASHES = {
    V / 'physical/zhang.csv': '477744b83a3d51b8d5d7a3b02940934ae5da63328eef6426a7b2d581a47a93f0',
    PILOT / 'times.csv': 'f278826bc63f0039f1003a2e6ce353b39e59b381d691d7db2d32c6c12e21a131',
}


def files():
    """Small, self-contained replay subset with the repository directory layout."""
    yield from TESTS
    yield from HASHES
    yield AUDIT / 'scheduling.py'
    for folder, names in (
        (HERE, 'reproduce.py REPRODUCE.md serial.py serial.csv common.csv'),
        (V, 'inverse.py retime.py sequence.py endpoint.py physical/extract.py'),
        (V / 'variation', 'lithium.py planner.py'),
        (C / 'pathcheck', 'grid.py histories.py record.py grid.csv replay.csv packing.csv'),
        (PILOT, 'records.py deadline.py witness.py horizons.csv commands.csv witnesses.csv'),
        (C / 'span', 'span_lower.py span_upper.py span_replay.py lower/chain.py lower/bounds.csv'),
        (CLOCK, 'continuous.py observe.py steps.py tables.py general/certificate.py '
                'groups.csv limits.csv observed.csv policy.csv replay.csv'),
    ):
        for name in names.split():
            yield folder / name


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def rows(path):
    with path.open() as stream:
        return list(csv.DictReader(stream))


def inputs(zhang, capkova):
    # Read text with universal newlines so CRLF checkouts preserve the fingerprint.
    for path, digest in HASHES.items():
        check(sha256(path.read_text(encoding='utf-8').encode()).hexdigest() == digest,
              f'Changed input {path.name}')
    print('Verified Zhang and Capkova derived data hashes.')
    if zhang:
        import extract
        check(extract.zhang(zhang) == (V / 'physical/zhang.csv').read_text(),
              'Zhang figure extraction')
        print('Zhang source PDF matched the figure table.')
    if capkova:
        import records
        records.save('times', records.events(records.read(capkova, 1, fetch=False)), False)
        print('Capkova source trace matched the timing table.')


def common():
    import deadline as dl
    import grid
    import record
    import records
    import witness
    import chain

    w = dl.W
    anchors = sorted(chain.old_data())
    check(len(anchors) == 6 and anchors == [
        (r.hours/2, 1/(2*r.rate), r.low, r.high) for r in dl.DATA], 'six anchor intervals')
    check([r.hours*60 for r in dl.DATA] == [10, 20, 30, 60, 120, 300]
          and dl.DATA[-1].observed == F('.858788'), 'historical row selection')
    check((w.a, w.b, w.d) == (chain.a, chain.b, chain.d), 'trim or goal')
    prior = dl.BAND.limits(w.g.target)
    check(prior.low+w.g.mismatch == w.a and prior.high-w.g.mismatch == w.b, 'prior')
    print(f'Prior at 330 min, mAh [{float(1000*prior.low):.6f}, {float(1000*prior.high):.6f}]')
    check(w.g.mismatch == F('.032') and w.d+2*w.g.mismatch == F('.100'), 'width')
    for name, data in record.tables().items():
        check((grid.HERE / name).read_text() == data, f'Changed common grid table {name}')
    check(record.clearance(w, 48)[0] > w.d >= record.clearance(w, 49)[0], 'continuous count')
    check(w.phases(1) == (50, 50, 0) and w.count(30) == 68 and w.count(60) is None,
          'common-origin clock counts')
    print('Common origin, continuous 49, one second 50, 30 seconds 68, whole minutes infeasible.')

    dl.run()
    records.save('witnesses', witness.rows(), False)
    at = dl.seconds(dl.optimum(1, 50)[0])
    check(at == F(375173, 2165) and dl.optimum(1, 49) is None, '50-test deadline')
    need = list(witness.pack(50))
    check(len(need) == 51 and all(l <= h and p.w.d > w.d for _, p, l, h in need),
          'one millisecond earlier')
    print(f'50-test decision offset {float(at):.9f} s. At 1 ms earlier, 51 disjoint requirements.')


def staggered():
    import certificate
    import chain
    import continuous
    import deadline
    import observe
    import scheduling as audit
    import steps
    import tables

    tables.verify()
    first, *stages = steps.program()
    check(tuple(steps.K-x for x in first) == (15201, 16182), 'first two command ages')
    check(all(len(t) == 2592 for t in stages) and steps.GAPS == (5241, 5371, 5295),
          'whole-second policy')
    check(steps.K+observe.FINAL == deadline.check_last() == F('19975.2'), 'last decision age')
    check(sum(steps.GAPS)+steps.K+observe.FINAL == F('35882.2'), 'decision horizon')
    four = audit.prices((1,)*4, audit.d)[0]
    check(four == 7200*chain.FULL[4](chain.a) < audit.b, 'four fully sequential tests')
    print(f'Four serial probes reach at most {float(four/F("7.2")):.6f} of 968.788 mAh.')
    print('Five suffice. First ages 15201 and 16182 s. Origin gaps 5241, 5371 and 5295 s.')
    print('Guaranteed decision by 19975.2 s after last origin, 35882.2 s after first.')

    plans = {g: continuous.restriction(g) for g in continuous.partitions()}
    check(len(plans) == 16 and sum(x is None for x in plans.values()) == 11,
          'ordered groupings')
    check(all(audit.prices(g, audit.d)[1] == time for g, time in plans.items()),
          'opposite directions of the interval argument')
    duration = sum(continuous.optimum()[2])/60
    check(F('263.7272152877') < duration < F('263.7272152878'), 'continuous optimum')
    check(sum(int(r['candidates']) for r in rows(CLOCK / 'limits.csv')) == 19656,
          'integer candidate count')
    audit.integers()
    print(f'Restricted optimum {float(duration):.10f} min continuous, 15907 s on integer clock.')
    check(chain.table() == (C / 'span/lower/bounds.csv').read_text(), 'earlier lower ledger')
    bounds = (120*steps.c.lower(), chain.lower(), certificate.lower())
    for value, lower in zip(bounds, ('196.8280341488', '215.2425519705', '220.2430534331')):
        check(F(lower) < value < F(lower)+F('1e-10'), 'unrestricted lower certificate')
    print('Successive general lower bounds in minutes', *(f'{float(x):.10f}' for x in bounds))

    cases = {r['clock']: r for r in rows(CLOCK / 'replay.csv')}
    check([int(cases[k]['cases']) for k in ('continuous', 'seconds')] == [276, 276],
          'synthetic replays')
    r = cases['seconds']
    check((r['corner_checks'], r['extra_packets'], r['last_still_pending'])
          == ('3040', '33', '15'), 'synthetic timing counts')
    print('276 synthetic histories per clock. Integer timing corners 3040, final pending cases 15.')
    measured = rows(CLOCK / 'observed.csv')
    for rule, count, expected in [('equal', 16, 8), ('previous', 15, 10)]:
        fits = [int(r['fits']) for r in measured
                if r['plan'] == 'whole_minute' and r['planning'] == rule]
        check((len(fits), sum(fits)) == (count, expected), 'overlapping timing windows')
        print(f'273-minute plan, {rule} duration forecast. {sum(fits)}/{len(fits)} windows fit.')


def sensitivity():
    import deadline
    import grid
    import scheduling as audit

    audit.sensitivity()
    # Repeat from the other end of the interval and recondition on all six readings.
    w = deadline.W
    limit = (F(100)-1000*w.floor(1)[0])/2
    check(limit == (720-F(101349, 430))/F('14.4'), 'whole-second mismatch boundary')
    for mh, count in [('31.973449', 49), ('31.973450', 50), ('32', 50), ('32.027810', 50),
                      ('32.027811', 51), ('32.20', 54), ('33.15', 94), ('33.60', 198),
                      (limit, 228), (limit+F('1e-8'), None)]:
        u = F(mh)/1000
        prior = grid.lithium.prior(deadline.DATA, u).limits(w.g.target)
        check((prior.low+u, prior.high-u) == (w.a, w.b), 'trim changed')
        g = replace(w, g=replace(w.g, mismatch=u), d=F('.100')-2*u)
        check(g.count(1) == count, f'common-origin count at {mh}')
        if count is not None:
            check(audit.batch_count(7200*g.d) == count, 'reverse sweep')
    print('Both sweeps matched for all finite counts. Above the boundary the grid has a gap.')
    invoke(HERE / 'serial.py')
    thresholds = rows(HERE / 'serial.csv')
    check([int(r['budget']) for r in thresholds] == list(range(2, 7)), 'serial budgets')
    u = [F(r['mismatch_mAh_fraction']) for r in thresholds]
    check(u[2] < 32 <= u[3] < F('33.15') < u[4] == limit, 'serial sensitivity')
    print('Maximum mismatch in mAh for 2 through 6 serial tests',
          *(f'{float(v):.10f}' for v in u))


def invoke(path, expected=None):
    result = subprocess.run([sys.executable, '-B', '-S', str(path)], cwd=path.parent,
                            text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if result.returncode or expected is None:
        print(result.stdout, end='', flush=True)
        result.check_returncode()
        return 0
    count = re.search(r'^Ran (\d+) tests? in ', result.stdout, re.M)
    check(count and int(count[1]) == expected and result.stdout.rstrip().endswith('OK'),
          f'Expected {expected} passing tests in {path}. Got {result.stdout}')
    print(path.name, count[1], 'passed')
    return int(count[1])


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--files', action='store_true', help='only print portable repo-relative paths')
    cli.add_argument('--tests', action='store_true', help='also run the supporting unit tests')
    cli.add_argument('--zhang', type=Path, help='also re-extract from zh.pdf in this directory')
    cli.add_argument('--capkova', type=Path, help='also check the local raw timing file in this directory')
    args = cli.parse_args()
    if args.files:
        for path in files():
            print(path.relative_to(ROOT).as_posix())
        return
    if not __debug__:
        cli.error('Enable assertions. Remove -O or PYTHONOPTIMIZE.')
    modules = (CLOCK, CLOCK / 'general', PILOT, C / 'span/lower', V / 'physical', AUDIT)
    sys.path[:0] = map(str, modules)
    # Load clock/tables.py first. The historical solver adds a different
    # directory containing its own tables.py to the import path.
    import tables
    check(Path(tables.__file__).resolve() == CLOCK / 'tables.py', 'clock module resolution')
    inputs(args.zhang, args.capkova)
    common()
    staggered()
    sensitivity()
    if args.tests:
        total = sum(invoke(path, count) for path, count in TESTS.items())
        print(f'{total} tests passed in {len(TESTS)} suites.')
    print('PASS. Recovery scheduling calculations checked.')


if __name__ == '__main__':
    main()
