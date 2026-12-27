"""Fetch and verify paired A123 capacity-test CSVs, including unpaired members.

Anselma, Kollmeyer, Lempert and Zhao (2023), Borealis v1.1,
https://doi.org/10.5683/SP3/23MFNE (catalog CC BY-SA 4.0).
Keep the supplied raw directory outside the repository.
"""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import csv
import io
from pathlib import Path
import zipfile

from borealis import LENGTH, MANIFEST as HPPC_MANIFEST, chunk, get, path_for

MANIFEST = HPPC_MANIFEST.with_name('a123_capacity.tsv')
COUNTS = {652693: (31, 30), 652694: (43, 43), 652727: (48, 46)}
SUFFIXES = ('_Cap_1Ca.csv', '_Cap_1Cb.csv')


def directory(source):
    size = LENGTH[source]
    start = size - 300000
    with zipfile.ZipFile(io.BytesIO(chunk(source, start, size - 1))) as tail:
        for item in tail.infolist():
            # Include the extra Charges, TS and WLTP prefixes without pairing by name.
            if not item.filename.endswith(SUFFIXES):
                continue
            if item.compress_type != zipfile.ZIP_DEFLATED:
                raise ValueError(f'Unexpected compression for {item.filename}')
            yield dict(archive=source, name=item.filename, offset=start + item.header_offset,
                       compressed=item.compress_size, bytes=item.file_size, crc32=item.CRC)


def pinned():
    with MANIFEST.open() as stream:
        for row in csv.DictReader(stream, delimiter='\t'):
            yield {k: v if k == 'name' else int(v) for k, v in row.items() if k != 'sha256'}


def fetch(folder, write=False, offline=False):
    if write and offline:
        raise ValueError('Refresh the manifest only against the live ZIP directories')
    entries = list(pinned()) if offline else [e for a in LENGTH for e in directory(a)]
    expected = Counter({(a, suffix): n for a, pair in COUNTS.items()
                        for suffix, n in zip(SUFFIXES, pair)})
    actual = Counter()
    paths = set()
    for entry in entries:
        path = path_for(folder, entry).resolve()
        if not path.is_relative_to(folder.resolve()) or path in paths:
            raise ValueError(f'Unexpected archive path {path}')
        paths.add(path)
        if offline and not path.is_file():
            raise FileNotFoundError(path)
        actual[entry['archive'], entry['name'][-len(SUFFIXES[0]):]] += 1
    if actual != expected:
        raise ValueError(f'Changed capacity inventory {actual}')
    if not offline and not write and entries != list(pinned()):
        raise ValueError('Capacity ZIP directories differ from the manifest')
    with ThreadPoolExecutor(max_workers=4) as pool:
        rows = list(pool.map(lambda entry: get(folder, entry), entries))
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=rows[0], delimiter='\t', lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    if write:
        MANIFEST.write_text(buf.getvalue())
    elif MANIFEST.read_text() != buf.getvalue():
        raise ValueError('Capacity file checksums differ from the manifest')
    print(f'Checked {len(rows)} capacity CSVs in three Borealis archives.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--offline', action='store_true', help='check local files only')
    mode.add_argument('--write', action='store_true', help='regenerate the source manifest')
    args = parser.parse_args()
    fetch(args.folder, args.write, args.offline)
