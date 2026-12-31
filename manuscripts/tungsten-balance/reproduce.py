"""Run offline consistency checks, with optional local original data."""
import argparse
from hashlib import sha256
import sys
import unittest

from balance import HERE, ROOT, REDOX, verify
import source_check
import trial

HASH = {
    REDOX/'wash_anchors.csv': '19dc5fa7745fae2d0e2bbe08f5affc23cf494f4355ceae0a172a3f54adae947f',
    REDOX/'wash_icp.csv': '044a22f5dcb7b5c3b22581e506fb6388a0e9df18fe1eee2566cb69484e810b0c',
    HERE/'source_endpoints.csv': '4aae81302729ccd725085687cdc2d57174328d5a8cacecf58b18b52ffa0b3b27',
    HERE/'trial_example.csv': '5fea4465fcea877b38622558e0a69c2d69fb799f76ad18642ed1e94f25755bf4'
}


def files():
    yield from HASH
    for folder, names in (
        (HERE, 'reproduce.py REPRODUCE.md balance.py bounds.csv frontier.csv '
               'test_balance.py test_readings.py source_check.py source-audit.md '
               'trial.py test_trial.py trial.md'),
        (REDOX, 'wash.py source.py chemistry.py wash_assay.csv wash_bracket.csv '
                'wash_check.csv wash_chemistry.csv wash_effect.csv wash_null.csv '
                'wash_solution.csv wash_stress.csv'),
    ):
        for name in names.split():
            yield folder/name


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


def replay(originals):
    for file, digest in HASH.items():
        check(sha256(file.read_text(encoding='utf-8').encode()).hexdigest()==digest,
              'Input mismatch '+file.name)
    print('Four input tables matched.')
    sys.path.insert(0, str(REDOX))
    import source
    import wash
    for name, fn in [('bracket', wash.parts), ('effect', wash.effects),
                     ('chemistry', wash.stoich), ('null', wash.passive),
                     ('stress', wash.sensitivity), ('assay', wash.assay),
                     ('solution', wash.solution)]:
        source.save('wash_'+name+'.csv', fn())
    print('Matched seven legacy tables from anchors and published elemental ratios.')
    if originals:
        check(source_check.extract(originals)==source_check.TABLE.read_text(),
              'Re-read native endpoints differ')
        source.save('wash_check.csv', wash.corroborate(originals))
        print('Rendered support for 111 visible positions matched.')
    source_check.compare()
    verify()
    for name, (_, q, e) in trial.read(HERE/'trial_example.csv').items():
        print(name, 'charge', trial.verdict(q), 'energy', trial.verdict(e))


def tests():
    suite = unittest.defaultTestLoader.loadTestsFromNames(
        ['test_balance', 'test_readings', 'test_trial'])
    outcome = unittest.TextTestRunner(verbosity=1, stream=sys.stdout).run(suite)
    check(outcome.wasSuccessful() and outcome.testsRun==19 and not outcome.skipped,
          'Expected 19 passing tests')


if __name__ == '__main__':
    from pathlib import Path
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--originals', type=Path, help='Folder with three PMC source files')
    cli.add_argument('--tests', action='store_true')
    cli.add_argument('--files', action='store_true')
    args = cli.parse_args()
    if args.files:
        for path in files():
            print(path.relative_to(ROOT).as_posix())
        sys.exit()
    if not __debug__:
        cli.error('Enable Python assertions.')
    replay(args.originals)
    if args.tests:
        tests()
    print('PASS. Cathode mass balance checked.')
