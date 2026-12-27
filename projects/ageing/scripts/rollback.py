"""A15. Audit counter discontinuities in the same steps used by the transfer study."""
import argparse
import csv
from hashlib import sha3_512
from itertools import groupby
from pathlib import Path

from cycling_energy import artifact
from voltage import table


def audit(path, source):
    with path.open(encoding='latin1') as stream:
        for line in stream:
            if line.startswith('~Time['):
                labels = line.rstrip().split('\t')
                if [labels[j] for j in (1,2,3,5,6,10,13,16)] != [
                        'DataSet','t-Step[h]','Line','U[V]','I[A]','Ah-Step','Wh-Step','State']:
                    raise ValueError(path)
                break
        groups = groupby(csv.reader(stream,delimiter='\t'), lambda r:int(r[3]))
        index = 0
        for n, rows in groups:
            if n not in (11,12,17,18):
                continue
            if n != (11,12,17,18,17,18)[index]:
                raise ValueError(path)
            index += 1
            if index in (3,4):
                continue
            last = next(rows)
            count = repeated = 0
            peak = float('-inf')
            for row in rows:
                dt = float(row[2])-float(last[2])
                if dt < 0:
                    raise ValueError(path)
                delta = 1000*(float(row[10])-float(last[10]))
                count += 1
                repeated += int(last[1]==row[1])
                if delta > peak:
                    peak = delta
                    pair = dict(before_id=last[1], after_id=row[1], before_state=last[16],
                                after_state=row[16], before_V=float(last[5]), after_V=float(row[5]),
                                before_A=float(last[6]), after_A=float(row[6]),
                                dt_s=dt*3600, delta_mAh=delta,
                                delta_Wh=float(row[13])-float(last[13]))
                last = row
            if count:
                yield dict(record=source['record'],cell=source['cell'],step=n,
                           excluded=source['excluded'],intervals=count,repeated_id=repeated,**pair)
            if index==6:
                return
        raise ValueError(path)


def scan(folder):
    refs = {r['record']:r for r in table('follow_up_references')}
    data = table('cycling_inputs')+table('repeat_inputs')+table('sequence_inputs')
    if len(data)!=525:
        raise ValueError('incomplete inventory')
    for row in data:
        source = refs.get(row['record'])
        path = folder/row['record']
        if source:
            path = folder/f"{int(source['visit']):02}_CheckUp"/row['record']
        if sha3_512(path.read_bytes()).hexdigest() != (source or row)['sha3_512']:
            raise ValueError(path)
        yield from audit(path,row)


def analyze(rows):
    for step in (11,12,17,18):
        keep = [r for r in rows if int(r['step'])==step]
        top = max(keep,key=lambda r:float(r['delta_mAh']))
        yield dict(step=step,steps_with_intervals=len(keep),intervals=sum(int(r['intervals']) for r in keep),
                   repeated_id=sum(int(r['repeated_id']) for r in keep),
                   above_1mAh=sum(float(r['delta_mAh'])>1 for r in keep),
                   max_mAh=top['delta_mAh'],record=top['record'])


def run(folder=None,write=False):
    if folder:
        steps = list(scan(folder))
        # Retain step maxima and totals so a different descriptive threshold is auditable.
        artifact('steps',steps,write,'rollback')
    artifact('summary',list(analyze(table('rollback_steps'))),write,'rollback')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--raw', type=Path)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    run(args.raw,args.write)
