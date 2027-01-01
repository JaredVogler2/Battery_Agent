"""Rebuild the portable F21 and F22 subset from a pinned Git commit."""
import argparse
import csv
import hashlib
from io import BytesIO, StringIO
from pathlib import Path
import subprocess
import zipfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
REV = '8908b9bbca782cfdcb51722b9d90ace321b2e7de'
WEB = f'https://github.com/JaredVogler2/Battery_Agent/blob/{REV}/'
TARGETS = ('projects/frontiers/advances', 'projects/frontiers/cold-electrolyte',
           'projects/frontiers/flow-inventory', 'projects/frontiers/verify.py',
           'research/patents/solutions', 'research/patents/sources.csv', 'research/patents/search.py')
PACKAGE = 'Battery-F21-F22.zip'


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT)


def original(path):
    return git('show', f'{REV}:{path}')


def manifests(files):
    return ''.join(f'{hashlib.sha256(b).hexdigest()}  {name}\n'
                   for name, b in sorted(files.items())).encode()


def build():
    names = git('ls-tree', '-r', '--name-only', REV, '--', *TARGETS).decode().splitlines()
    files = {name: original(name) for name in names}
    # Preserve the study files byte for byte. For the two wider repository
    # indexes, supply a link and just the context needed by this subset.
    rows = csv.reader(StringIO(original('research/claims.csv').decode()))
    table = StringIO()
    out = csv.writer(table, lineterminator='\n')
    out.writerow(next(rows))
    out.writerows(r for r in rows if r[0].startswith(('F21', 'F22')))
    files['research/claims.csv'] = table.getvalue().encode()
    files['research/disclosures.md'] = (
        '# Public disclosures\n\nF21 and F22 were posted to a public repository. '
        'Public releases may limit patent filing options. '
        f'[Complete disclosure inventory]({WEB}research/disclosures.md)\n').encode()
    files['research/patents/README.md'] = (
        '# US grant archive\n\n## Reproduction\n\nThe offline check uses the records in '
        '[solutions](solutions/). For optional download and full replay use [search.py](search.py) '
        f'with the [source instructions]({WEB}research/patents/README.md#reproduction). '
        'Then run [the F21 and F22 screen](solutions/README.md#search-boundary-and-replay).\n').encode()
    for path in ('START-HERE.txt', 'review.py'):
        files[path] = (HERE/path).read_bytes()
    files['SHA256SUMS'] = manifests(files)
    result = BytesIO()
    with zipfile.ZipFile(result, 'w') as z:
        for path, data in sorted(files.items()):
            info = zipfile.ZipInfo('Battery-F21-F22/'+path, (2027, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            z.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    return result.getvalue()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    output = {PACKAGE: build()}
    output['SHA256SUMS'] = manifests(output)
    write = parser.parse_args().write
    for name, b in output.items():
        target = HERE/name
        if write:
            target.write_bytes(b)
        if target.read_bytes() != b:
            raise ValueError(f'Check the pinned sources and zlib version for {name}')
    print(output['SHA256SUMS'].decode().strip())
