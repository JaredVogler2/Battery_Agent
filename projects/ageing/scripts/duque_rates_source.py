"""A46. Fetch or verify the Samsung 30T 0.5C and 2C discharge MAT files.

Duque, Kollmeyer and Naguib, Borealis v2.0, https://doi.org/10.5683/SP3/UYPYDJ
(catalog CC BY-SA 4.0). Keep raw data outside git. The linked 1C manifest
is separate. Full ZIP MD5s identify the catalog entries. These partial reads
check each extracted file's ZIP length, CRC and pinned SHA-256.
"""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import csv
from hashlib import sha256
import json
from pathlib import Path
import struct
from urllib.request import urlopen
import zipfile
import zlib

import duque_source as source

MANIFEST = source.MANIFEST.with_name('duque_rates.tsv')
MARKERS = ('_0.5C_dchg_', '_2C_dchg_')


def directory(archive):
    size = source.ARCHIVES[archive][0]
    tail = source.Tail(source.chunk(archive, size - 600000, 600000), size)
    with zipfile.ZipFile(tail) as z:
        return [dict(archive=archive, name=f.filename, offset=f.header_offset,
                     compressed=f.compress_size, bytes=f.file_size, method=f.compress_type,
                     crc32=f.CRC) for f in z.infolist()
                if f.filename.endswith('.mat') and any(m in f.filename for m in MARKERS)]


def groups(rows):
    """Combine nearby members to reduce requests. Never cross archive boundaries."""
    batch = []
    for r in rows:
        if batch:
            prev = batch[-1]
            gap = r['offset'] - prev['offset'] - prev['compressed']
            if r['archive'] != prev['archive'] or not 0 < gap <= 25000:
                yield batch
                batch = []
        batch.append(r)
    if batch:
        yield batch


def acquire(folder, batch):
    if len(batch) == 1:
        return source.get(folder, batch[0])
    start = batch[0]['offset']
    end = batch[-1]['offset'] + batch[-1]['compressed'] + 256
    raw = source.chunk(batch[0]['archive'], start, end-start)
    for r in batch:
        pos = r['offset'] - start
        n, extra = struct.unpack_from('<HH', raw, pos+26)
        if (raw[pos:pos+4] != b'PK\x03\x04' or raw[pos+30:pos+30+n].decode() != r['name']
                or struct.unpack_from('<H', raw, pos+8)[0] != r['method']):
            raise ValueError(f"Unexpected ZIP member {r['name']}")
        i = pos + 30 + n + extra
        data = raw[i:i+r['compressed']]
        if r['method'] == zipfile.ZIP_DEFLATED:
            data = zlib.decompress(data, -15)
        elif r['method'] != zipfile.ZIP_STORED:
            raise ValueError('Unknown compression')
        if (len(data) != r['bytes'] or zlib.crc32(data) != r['crc32']
                or sha256(data).hexdigest() != r['sha256']):
            raise ValueError(f"Failed member verification {r['name']}")
        path = folder / str(r['archive']) / r['name']
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)


def fetch(folder, offline=False):
    with MANIFEST.open() as stream:
        rows = [{k: v if k in ('name', 'sha256') else int(v) for k, v in row.items()}
                for row in csv.DictReader(stream, delimiter='\t')]
    counts = Counter(m for r in rows for m in MARKERS if m in r['name'])
    if counts != dict(zip(MARKERS, (1135, 289))) or len(rows) != 1424:
        raise ValueError('Unexpected 0.5C or 2C inventory')
    paths = [folder / str(r['archive']) / r['name'] for r in rows]
    if len(set(paths)) != len(rows) or any(not p.resolve().is_relative_to(folder.resolve()) for p in paths):
        raise ValueError('Invalid or repeated output path')
    if not offline:
        with urlopen(source.CATALOG, timeout=60) as stream:
            files = [item['dataFile'] for item in json.load(stream)['data']['files']]
        if {f['id']: (f['filesize'], f['checksum']['value']) for f in files
                if f['filename'].endswith('.zip')} != source.ARCHIVES:
            raise ValueError('Catalog metadata changed')
        with ThreadPoolExecutor(max_workers=4) as pool:
            live = [r for part in pool.map(directory, sorted(source.ARCHIVES)) for r in part]
            if live != [{k: v for k, v in r.items() if k != 'sha256'} for r in rows]:
                raise ValueError('ZIP directories differ from the pinned manifest')
            missing = (r for r, path in zip(rows, paths) if not path.is_file())
            list(pool.map(lambda batch: acquire(folder, batch), groups(missing)))
    for row in rows:
        source.get(folder, row, offline=True)
    print(f'Checked {counts[MARKERS[0]]} half-rate and {counts[MARKERS[1]]} double-rate files.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--offline', action='store_true', help='check only local discharges')
    args = parser.parse_args()
    fetch(args.folder, args.offline)
