"""Fetch an equal number of check-ups per identifier, preserving source checksums."""
import csv
import hashlib
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys
import time
from audit import download, ROOT, PIN


def sample(start=0, stop=4):
    with (ROOT/'folds.csv').open() as f:
        rows = list(csv.DictReader(f))
    cells = defaultdict(list)
    for r in rows:
        cells[r['cell']].append(r)
    assert len(cells)==33 and min(map(len,cells.values()))>=4
    return [r for cell in sorted(cells)
            for r in sorted(cells[cell], key=lambda x:x['sha3_512'])[start:stop]]


def manifest(folder):
    raw=folder/'checksums.sha3-512'
    if not raw.exists():
        raw.write_bytes(download(raw.name))
    if hashlib.sha256(raw.read_bytes()).hexdigest()!=PIN:
        raise ValueError('changed manifest')
    return {p.replace(chr(92),'/'):h for h,p in
            (line.split(' *',1) for line in raw.read_text().splitlines())}


def file_for(r,folder):
    return folder/(Path(r['path']).stem+'.txt')


def main(folder, repeat=False, remaining=False):
    folder.mkdir(parents=True,exist_ok=True)
    lookup=manifest(folder)
    def fetch(r):
        source=r['path'][:-3]+'txt'
        path=file_for(r,folder)
        for attempt in range(4):
            try:
                data=path.read_bytes() if path.exists() else download(source)
                if hashlib.sha3_512(data).hexdigest()!=lookup[source]:
                    raise ValueError('wrong checksum for '+source)
                if not path.exists():
                    path.write_bytes(data)
                return
            except OSError:
                if attempt==3:
                    raise
                time.sleep(2**attempt)
    if repeat and remaining:
        raise ValueError('choose a single sample')
    rows=sample(10,None) if remaining else sample(4,10) if repeat else sample()
    if len(set(file_for(r,folder) for r in rows))!=len(rows):
        raise ValueError('filename collision')
    with ThreadPoolExecutor(max_workers=5) as pool:
        list(pool.map(fetch,rows))


if __name__=='__main__':
    main(Path(sys.argv[1]), '--repeat' in sys.argv[2:], '--remaining' in sys.argv[2:])
