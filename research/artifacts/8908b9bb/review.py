"""Verify the two-study package after extraction using Python 3.11 or later."""
import argparse
import csv
from hashlib import file_digest
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent


def verify():
    files = set()
    for line in (HERE/'SHA256SUMS').read_text(encoding='utf-8').splitlines():
        digest, name = line.split('  ', 1)
        path = (HERE/name).resolve()
        if not path.is_relative_to(HERE) or path in files:
            raise ValueError(f'Unexpected manifest entry {name}')
        with path.open('rb') as file:
            if file_digest(file, 'sha256').hexdigest() != digest:
                raise ValueError(f'Changed file {name}')
        files.add(path)
    with (HERE/'research/claims.csv').open(encoding='utf-8', newline='') as f:
        claims = list(csv.DictReader(f))
    if {r['id'] for r in claims} != ({'F21'+s for s in 'abcdefgh'} | {'F22'+s for s in 'abcdef'}):
        raise ValueError('Missing claim')
    if any(HERE/r['evidence'] not in files for r in claims):
        raise ValueError('Missing evidence')
    print('Verified', len(files), 'file hashes and all 14 claim references.', flush=True)


def run(extended):
    verify()
    frontiers = HERE/'projects/frontiers'
    subprocess.run([sys.executable, '-B', '-S', str(frontiers/'verify.py'), '--only',
                    'electrolyte', 'flow', 'advances'], cwd=HERE, check=True)
    if extended:
        for script in ('lp_check.py', 'check_sheet.py'):
            subprocess.run([sys.executable, '-B', str(frontiers/'flow-inventory'/script)],
                           cwd=HERE, check=True)
    print('PASS. F21 and F22 package verified.')


if __name__ == '__main__':
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument('--extended', action='store_true', help='also require NumPy, SciPy and Node.js')
    run(arg.parse_args().extended)
