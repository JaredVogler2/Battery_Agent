"""A29. Link rest measurements at multiple times to the same 1C targets."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import csv
import io
from itertools import groupby
from math import isfinite
from pathlib import Path

from chemistry import repeated_prefix
from cycling_energy import artifact
from intermittent import exports
from voltage import table

TIMES = (1, 10, 60, 300, 900, 1800)
COLUMNS = (*TIMES, 'end')


def samples(parts):
    """Step clocks restart between adjacent pause lines 75 and 76."""
    elapsed = 0.
    points = []
    for part in parts:
        last = 0.
        for second, voltage, current in part:
            if (not all(map(isfinite, (second, float(voltage), current)))
                    or second < last or not 0 < float(voltage) < 6 or abs(current) > .0001):
                raise ValueError('pause clock, voltage or current')
            points.append((elapsed+second, voltage))
            last = second
        if not last:
            raise ValueError('empty pause')
        elapsed += last
    result = {}
    for t in COLUMNS:
        s,v = points[-1] if t=='end' else min(points,key=lambda p:abs(p[0]-t))
        if (t=='end' and abs(s-3600)>1) or (t!='end' and abs(s-t)>.25):
            raise ValueError(('unexpected sample time',t,s))
        result[f's_{t}'] = s
        result[f'V_{t}'] = v
    return result


def extract(job):
    path, key, expected = job
    raw = path.read_bytes()
    n = repeated_prefix(raw)
    model, temp, serial = key
    with io.TextIOWrapper(io.BytesIO(raw[n:]),encoding='latin1') as f:
        cell = None
        for line in f:
            if line.startswith('~Battery serial:'):
                cell = line.partition(':')[2].strip()
            if line.startswith('~Time['):
                header = line.strip().split('\t')
                break
        if serial != cell or not path.name.endswith(f'_{temp}Cel.txt'):
            raise ValueError('file identity')
        idx, sec, volt, current, clock, cmd = [header.index(v) for v in
            ('Line','t-Step[h]','U[V]','I[A]','~Time[h]','Command')]
        rows = []
        previous = None
        parts = []
        for step, batch in groupby(csv.reader(f, delimiter='\t'), key=lambda x:int(x[idx])):
            if step in (75,76):
                if previous != step-1:
                    raise ValueError('unexpected pause order')
                part = []
                for r in batch:
                    if r[cmd].lower() != 'pause':
                        raise ValueError('not a pause')
                    part.append((float(r[sec])*3600,r[volt],float(r[current])))
                parts.append(part)
                if step==76:
                    pulse = len(rows)+3
                    ref = expected[pulse]
                    record = samples(parts)
                    if (abs(float(r[clock])-float(ref['time_h'])) > 1e-8 or
                            abs(record['s_end']/3600-float(ref['pause_h'])) > 1e-8 or
                            abs(float(ref['last_V'])-float(record['V_end'])) > 1e-9):
                        raise ValueError('pause mismatch')
                    rows.append(dict(model=model, chamber=temp, cell=serial, pulse=pulse,
                                     repaired=bool(n), **record))
                    parts = []
            previous = step
    if parts or len(rows)!=len(expected):
        raise ValueError('missing target '+path.name)
    return rows


def inputs():
    files, targets = {}, {}
    for prefix in ('chemistry','intermittent'):
        for r in table(prefix+'_tests'):
            key = (r.get('model','CY'), int(r['chamber']), r['cell'])
            files[r['record']] = key
            targets[key] = {}
        for r in table(prefix+'_inputs'):
            if r['rate']=='1C' and int(r['pulse'])>=3:
                key = (r.get('model','CY'), int(r['chamber']), r['cell'])
                targets[key][int(r['pulse'])] = r
    if len(files)!=72 or len(targets)!=72:
        raise ValueError('incomplete inventory')
    return files, targets


def run(folder, write=False):
    files, targets = inputs()
    jobs = []
    for manifest in ('chemistry.tsv','intermittent.tsv'):
        for path,_ in exports(folder, False, manifest):
            key = files.pop(path.name)
            jobs.append((path,key,targets[key]))
    if files:
        raise ValueError('missing file')
    with ProcessPoolExecutor(max_workers=3) as pool:
        rows = [r for group in pool.map(extract,jobs) for r in group]
    artifact('voltages',rows,write,'pause')
    print('Checked', len(rows), 'matched pauses in',len(jobs),'1C series.')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--raw', type=Path, required=True)
    parser.add_argument('--write',action='store_true')
    args = parser.parse_args()
    run(args.raw,args.write)
