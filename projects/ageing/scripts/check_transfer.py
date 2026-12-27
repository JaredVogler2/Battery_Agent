"""Cross-check cumulative counters and chronology in the 525 transfer exports."""
import argparse
from collections import defaultdict
from hashlib import sha3_512
from pathlib import Path

from calendar_files import intermediate
from countercheck import cycles, close
from cycling_energy import artifact, stamp
from sequence import VISITS
from voltage import table


def audit(folder):
    files = {Path(p).name:(folder/Path(p).parent.name/Path(p).name,d)
             for p,d in intermediate(folder, ('01',*VISITS,'09'))}
    data = table('cycling_inputs') + table('sequence_inputs')
    data += table('repeat_inputs')
    if len(files)!=210 or len(data)!=525:
        raise ValueError('inventory')
    groups = defaultdict(list)
    summary = []
    for r in data:
        name = r['record']
        if name in files:
            path, digest = files[name]
            visit = int(path.parent.name[:2])
        else:
            path, digest, visit = folder/name, r['sha3_512'], 0
        if sha3_512(path.read_bytes()).hexdigest()!=digest:
            raise ValueError(path)
        with path.open(encoding='latin1') as f:
            header = {}
            for line in f:
                if line.startswith('~Time['):
                    break
                k,_,v = line[1:].partition(':')
                header[k] = v.strip()
        end = stamp(header['End of Test'])
        if end!=r.get('end',end) or stamp(header['Start of Test'])!=r['start'] or end<=r['start']:
            raise ValueError('timing '+name)
        groups[r['cell']].append((r['start'],end,visit))
        _, w, v = cycles(path)
        close(w[0],r['arrival_Wh'],1e-7)
        close(v,r['last_V'],1e-8)
        if 'ref_Wh' in r:
            close(w[2],r['ref_Wh'],1e-7)
        if visit:
            summary.append(dict(cell=r['cell'],visit=visit,start=r['start'],end=end,
                                record=name,arrival_Wh=w[0],ref_Wh=w[2],sha3_512=digest))
    for cell, series in groups.items():
        series.sort()
        for (_,end,num), (start,_,following) in zip(series,series[1:]):
            if start<=end or (num and following!=num+1):
                raise ValueError('history '+cell)
    if max(r['end'] for r in summary if r['visit']==1)>=min(r['start'] for r in summary if r['visit']>1):
        raise ValueError('calendar calibration timing')
    print('Verified cumulative energy, voltage and chronological order on',len(data),'exports.')
    return sorted(summary,key=lambda r:(r['cell'],r['visit']))


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    artifact('references',audit(args.folder),args.write,'follow_up')
