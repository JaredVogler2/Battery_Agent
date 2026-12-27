"""Build a cell-disjoint benchmark index from the TUM checksum manifest."""
from collections import Counter, defaultdict
import csv
import hashlib
from pathlib import Path
import re
import sys
import urllib.request

BASE = 'https://dataserv.ub.tum.de/public.php/dav/files/m1840745/'
PIN = '998701e530d7fb01b87ca760257a2129a4e8923c40912d0e25c284995b0c48d8'
ROOT = Path(__file__).resolve().parents[1]/'results'


def download(name):
    req = urllib.request.Request(BASE+name, headers={'X-Requested-With':'XMLHttpRequest'})
    with urllib.request.urlopen(req, timeout=120) as response:
        return response.read()


def parse(raw):
    records = []
    for line in raw.decode('utf-8-sig').splitlines():
        digest, path = line.split(' *',1)
        path = path.replace(chr(92), '/')
        parts = path.split('/')
        if parts[:3]!=['Sib_Aging_Data','ii_Checkups','cycle_ageing'] or not path.endswith('.mat'):
            continue
        if parts[3] not in ('All_Cells','Good_Cells') or not re.fullmatch('[0-9a-f]{128}',digest):
            raise ValueError(path)
        match = re.search(r'MJBRe_?(\d{3})_',parts[-1])
        if match is None:
            raise ValueError(path)
        records.append((digest,parts[3],parts[-2],match[1],path))
    return records


def index(records):
    copies = Counter(r[0] for r in records)
    canonical = {}
    cells = defaultdict(set)
    for digest,group,policy,cell,path in records:
        if group=='All_Cells':
            if digest in canonical:
                raise ValueError('duplicate in All_Cells')
            canonical[digest] = (policy,cell,path)
            cells[policy].add(cell)
    for digest,group,policy,cell,path in records:
        if digest not in canonical or canonical[digest][:2]!=(policy,cell):
            raise ValueError('unmatched or conflicting record')
    if sum(map(len,cells.values()))!=len(set.union(*cells.values())):
        raise ValueError('identifier crosses protocols')
    # Round robin within each protocol, using identifiers only.
    folds = {}
    offset = 0
    for p,ids in sorted(cells.items()):
        for i,c in enumerate(sorted(ids)):
            folds[p,c] = (offset+i)%3
        offset = (offset+len(ids))%3
    return [dict(protocol=p,cell='MJBRe'+c,fold=folds[p,c],copies=copies[d],
                 sha3_512=d,path=path) for d,(p,c,path) in sorted(canonical.items())]


def report(rows):
    sizes = Counter(r['cell'] for r in rows)
    result = []
    for p in sorted({r['protocol'] for r in rows})+['ALL']:
        subset = [r for r in rows if p=='ALL' or r['protocol']==p]
        selected = [r for r in subset if r['copies']>1]
        # Conditional on a test item, all other copies must also land in test to avoid overlap.
        paths = sum(r['copies'] for r in subset)
        raw = sum(r['copies']*(1-.2**(r['copies']-1)) for r in subset)/paths
        cell = sum(1-.2**(sizes[r['cell']]-1) for r in subset)/len(subset)
        result.append(dict(protocol=p,paths=paths,unique=len(subset),cells=len({r['cell'] for r in subset}),
                           curated_unique=len(selected),curated_cells=len({r['cell'] for r in selected}),
                           expected_duplicate_overlap=round(raw,10),expected_cell_overlap=round(cell,10)))
    return result


def save(name,rows):
    with (ROOT/name).open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def main():
    raw=download('checksums.sha3-512')
    if hashlib.sha256(raw).hexdigest()!=PIN:
        raise ValueError('source manifest changed')
    records=parse(raw)
    rows=index(records)
    if '--verify-sample' in sys.argv:
        sample=[]
        for digest,group,policy,cell,path in records:
            if path.endswith('/CY_18650-12P-Na_MJBRe001_CH00_4_7804.mat'):
                data=download(path)
                if hashlib.sha3_512(data).hexdigest()!=digest:
                    raise ValueError(path)
                sample.append(dict(path=path,bytes=len(data),sha3_512=digest))
        if len(sample)!=3 or len({r['sha3_512'] for r in sample})!=1:
            raise ValueError('sample changed')
        save('sample.csv',sample)
    save('folds.csv',rows)
    save('coverage.csv',report(rows))


if __name__=='__main__':
    main()
