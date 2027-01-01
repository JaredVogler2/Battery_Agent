"""Replay F01–F22 and the patent screens, with each suite in a fresh process."""
import argparse
import os
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
FIRST = ('diagnosis/test_diagnosis.py', 'healing/test_healing.py',
         'multivalent/test_spinel.py', 'oxygen/test_balance.py', 'adaptive/test_adaptive.py')
VALIDATION = {
    'diagnosis': ('extension', 'challenge', 'intervention', 'contrast',
                  'contrast/generalization', 'loop', 'reference', 'replication'),
    'healing': ('extension', 'alloy', 'alloy/audit', 'alloy/positive',
                'alloy/pairing/test_pair.py', 'alloy/pairing/art',
                'alloy/pairing/pressure', 'alloy/pairing/loading',
                'alloy/pairing/claims', 'alloy/pairing/stack', 'alloy/retention'),
    'multivalent': ('extension', 'monitor', 'device', 'device/comparison',
                    'device/collector', 'device/collector/return_path'),
    'oxygen': ('extension', 'instrument', 'converter', 'bench', 'transition', 'bridge',
               'reconfigure', 'reconfigure/art', 'redox', 'redox/fractions',
               'redox/fractions/control', 'redox/yield', 'redox/tungsten',
               'redox/tungsten/evidence', 'redox/tungsten/test_models.py',
               'redox/tungsten/review/test_review.py'),
    'adaptive': ('test_sequence.py', 'check', 'rates', 'physical', 'variation',
                 'review', 'cohort', 'cohort/audit', 'cohort/pathcheck',
                 'cohort/deadlines', 'cohort/alkaline',
                 'cohort/span', 'cohort/span/lower', 'cohort/span/clock', 'cohort/span/clock/general',
                 'cohort/pilot', 'cohort/pilot/reference', 'cohort/pilot/forecast',
                 'cohort/pilot/forecast/art'),
}


def suites():
    yield 'earlier', tuple(HERE/p for p in FIRST) + tuple(
        HERE/Path(name).parent/stage/f'test_{stage}.py'
        for stage in ('next','prototype') for name in FIRST)
    for track, names in VALIDATION.items():
        root = HERE/track/'validation'
        paths = [root/'test_validation.py']
        for name in names:
            sub = root/name
            paths.append(sub if sub.suffix == '.py' else sub/f'test_{sub.name}.py')
        yield track, tuple(paths)
    patents = HERE.parents[1]/'research'/'patents'
    yield 'patents', (patents/'test_patents.py', patents/'international'/'test_protocol.py')
    yield 'electrolyte', (HERE/'cold-electrolyte'/'test_electrolyte.py',)
    yield 'flow', (HERE/'flow-inventory'/'test_inventory.py',)
    yield 'advances', (HERE/'advances'/'charts.py', patents/'solutions'/'scan.py')


def verify(only=None):
    count = 0
    registered = {p for _, paths in suites() for p in paths}
    # test_prototype.load_tests already includes this file.
    registered.add(HERE/'healing/prototype/test_throughput.py')
    missing = sorted(set(HERE.rglob('test_*.py')) - registered)
    if missing:
        raise RuntimeError(f'Unregistered frontiers tests: {missing}')
    for group, paths in suites():
        if only and group not in only:
            continue
        for path in paths:
            print(f'Checking {path.relative_to(HERE.parents[1])}', flush=True)
            flags = ['-v'] if path.name.startswith('test_') else []
            subprocess.run([sys.executable, '-B', str(path), *flags], cwd=path.parent,
                           check=True, env=dict(os.environ, OPENBLAS_NUM_THREADS='1'))
            count += 1
    message = 'selected groups' if only else 'F01–F22 and the patent screens'
    print(f'Checked {message} in {count} suites.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--only', nargs='+', choices=[name for name, _ in suites()])
    verify(parser.parse_args().only)
