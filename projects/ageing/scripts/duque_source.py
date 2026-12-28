"""Fetch or verify the author-extracted Samsung 30T 1C discharge traces only.

Duque, Kollmeyer and Naguib, Borealis v2.0, https://doi.org/10.5683/SP3/UYPYDJ
(catalog CC BY-SA 4.0). Supply a raw folder outside git. ZIP sizes and MD5s
are catalog identifiers. Partial downloads verify member lengths, CRC and SHA-256.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
import struct
import time
from urllib.request import Request, urlopen
import zipfile
import zlib

MANIFEST = Path(__file__).resolve().parents[1] / 'duque.tsv'
CATALOG = ('https://borealisdata.ca/api/datasets/:persistentId/versions/2.0'
           '?persistentId=doi:10.5683/SP3/UYPYDJ')
FILES = 'https://borealisdata.ca/api/access/datafile/'
ARCHIVES = {
    650457: (2099403128, 'e5b807a23480799479e52f75d7cd4dc7'),
    650458: (1577609467, 'd8717cbd38eacda8e50632b330b5a94f'),
    652628: (2109870728, '93c376fc3b4a6412df47c6f903b76bd9'),
    646540: (1575493445, 'ee770ffc5cac6e8f3be81d1b5fac1cf0'),
    650456: (4744079970, '84eaf5ce52c8bd0baf569f099b513762'),
    652629: (2468985277, '3f540745897377663dc84cec8e5759f7'),
    652689: (1325146868, 'c9149a0859a01fdb9150075101e54763'),
    880398: (3682705091, '986d7db24e9fa468c8c331ec1f86eded'),
    880401: (3309528802, 'c926b293b364ffbe067704c5f6dd5220'),
}


def chunk(source, start, length):
    end = start + length - 1
    request = Request(FILES + str(source), headers={'Range': f'bytes={start}-{end}'})
    for attempt in range(4):
        try:
            with urlopen(request, timeout=60) as response:
                expected = f'bytes {start}-{end}/{ARCHIVES[source][0]}'
                if response.status != 206 or response.headers['Content-Range'] != expected:
                    raise ValueError(f'Unexpected response for {source}')
                data = response.read(length + 1)
                if len(data) == length:
                    return data
                raise OSError(f'Short read for {source}')
        except OSError:
            if attempt == 3:
                raise
            time.sleep(2**attempt)


class Tail(io.BytesIO):
    """Retain absolute offsets for ZIP64 locators while reading only the last bytes."""

    def __init__(self, data, total):
        super().__init__(data)
        self.origin = total - len(data)

    def tell(self):
        return super().tell() + self.origin

    def seek(self, offset, whence=0):
        return super().seek(offset if whence else offset - self.origin, whence) + self.origin


def directory(source):
    size = ARCHIVES[source][0]
    with zipfile.ZipFile(Tail(chunk(source, size - 600000, 600000), size)) as archive:
        return [dict(archive=source, name=f.filename, offset=f.header_offset,
                     compressed=f.compress_size, bytes=f.file_size, method=f.compress_type,
                     crc32=f.CRC) for f in archive.infolist()
                if '1c_dchg' in f.filename.lower() and f.filename.lower().endswith('.mat')]


def get(folder, row, offline=False):
    path = folder / str(row['archive']) / row['name']
    if not path.resolve().is_relative_to(folder.resolve()):
        raise ValueError(f'Invalid path {path}')
    missing = not path.is_file()
    if not missing or offline:
        data = path.read_bytes()
    else:
        raw = chunk(row['archive'], row['offset'], row['compressed'] + 256)
        n, extra = struct.unpack_from('<HH', raw, 26)
        if (raw[:4] != b'PK\x03\x04' or raw[30:30+n].decode() != row['name']
                or struct.unpack_from('<H', raw, 8)[0] != row['method']):
            raise ValueError(f'Unexpected ZIP member {path}')
        start = 30 + n + extra
        data = raw[start:start + row['compressed']]
        if row['method'] == zipfile.ZIP_DEFLATED:
            data = zlib.decompress(data, -15)
        elif row['method'] != zipfile.ZIP_STORED:
            raise ValueError(f'Unexpected compression for {path}')
    if (len(data) != row['bytes'] or zlib.crc32(data) != row['crc32']
            or sha256(data).hexdigest() != row['sha256']):
        raise ValueError(f'Failed integrity check for {path}')
    if missing:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)


def fetch(folder, offline=False):
    with MANIFEST.open() as stream:
        rows = [{k: v if k in ('name', 'sha256') else int(v) for k, v in row.items()}
                for row in csv.DictReader(stream, delimiter='\t')]
    if len(rows) != 289 or len({r['sha256'] for r in rows}) != 289:
        raise ValueError('Unexpected 1C manifest')
    with ThreadPoolExecutor(max_workers=5) as pool:
        if not offline:
            with urlopen(CATALOG, timeout=60) as response:
                files = [r['dataFile'] for r in json.load(response)['data']['files']]
            if {f['id']: (f['filesize'], f['checksum']['value']) for f in files
                    if f['filename'].endswith('.zip')} != ARCHIVES:
                raise ValueError('Borealis archive metadata changed')
            live = [r for group in pool.map(directory, sorted(ARCHIVES)) for r in group]
            if live != [{k: v for k, v in row.items() if k != 'sha256'} for row in rows]:
                raise ValueError('The 1C inventory differs from the pinned manifest')
        list(pool.map(lambda row: get(folder, row, offline), rows))
    print(f'Checked {len(rows)} 1C traces from {len(ARCHIVES)} Borealis archives.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--offline', action='store_true', help='check only the local files')
    args = parser.parse_args()
    fetch(args.folder, args.offline)
