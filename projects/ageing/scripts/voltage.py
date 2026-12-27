"""A07. Use other cells' first visits to estimate energy available at a later visit."""
import csv
from collections import defaultdict
from datetime import datetime
from hashlib import sha3_512
from pathlib import Path
import re
from statistics import mean, median
import sys

import numpy as np

from arrival import extract, audit
from audit import ROOT, save
from calendar_files import intermediate

MODELS = ('lookup', 'linear', 'assignment', 'median', 'own_first')


def table(stem):
    with (ROOT/(stem+'.csv')).open() as f:
        return list(csv.DictReader(f))


def raw(folder, visits=("01","09")):
    metadata = {r['cell']: r for r in table('calendar_metadata')}
    for source, digest in intermediate(folder, visits):
        path = folder/Path(source).parent.name/Path(source).name
        if sha3_512(path.read_bytes()).hexdigest() != digest:
            raise ValueError(path)
        cell, storage, visit = re.search(r'(MJBRe\d+)_Calendar(\d+)Cel_CU_(\d+)', path.name).groups()
        with path.open(encoding='latin1') as stream:
            meta = {}
            for line in stream:
                if line.startswith('~Time['):
                    break
                k, _, v = line[1:].partition(':')
                meta[k] = v.strip()
        stamp = datetime.strptime(meta['Start of Test'], '%d.%m.%Y %H:%M:%S').isoformat()
        channel, pause, records = extract(path, cell, 'final', stamp)
        _, checks = audit(records, cell, visit)
        worst = max(max(r['mAh_error_pct'], r['Wh_error_pct']) for r in checks)
        reason = []
        if pause['duration_h'] < 1.9:
            reason.append('short rest')
        if worst > .5:
            reason.append('integration error')
        yield dict(cell=cell, visit=visit, storage=storage, suffix=metadata[cell]['suffix'],
                   start=stamp, channel=channel, plan=meta['Testplan'], record=path.name,
                   pause_h=pause['duration_h'], last_V=pause['end_V'], discharge_C=records[11]['start_C'],
                   arrival_Wh=sum(records[n]['Wh'] for n in (11,12)), max_error_pct=worst,
                   sign_disagreement=any(r['sign_disagreement'] for r in checks),
                   excluded=', '.join(reason))


def voltage_models(train, test):
    """A07 voltage-only comparisons shared by calendar and cycling tests."""
    if any(r['cell'] == test['cell'] for r in train):
        raise ValueError('serial leakage')
    pairs = defaultdict(list)
    for r in train:
        pairs[float(r['last_V'])].append(float(r['arrival_Wh']))
    x = sorted(pairs)
    y = [mean(pairs[v]) for v in x]
    v = float(test['last_V'])
    # The regression uses individual cells. Only lookup knots average exact voltage ties.
    a = np.array([float(r['last_V']) for r in train])
    b = np.array([float(r['arrival_Wh']) for r in train])
    if len(x) < 2:
        raise ValueError('no voltage variation')
    slope = ((a-a.mean()) @ (b-b.mean())) / ((a-a.mean()) @ (a-a.mean()))
    return dict(lookup=float(np.interp(v, x, y)), linear=float(b.mean()+slope*(v-a.mean())),
                median=median(map(float,b)), clipped=v<x[0] or v>x[-1])


def estimate(train, test):
    v = voltage_models(train, test)
    return dict(lookup=v['lookup'], linear=v['linear'],
                assignment=mean(float(r['arrival_Wh']) for r in train if r['suffix']==test['suffix']),
                median=v['median'], clipped=v['clipped'])


def predict(data, final):
    keys = {(r['visit'], r['cell']) for r in data}
    if len(keys)!=len(data) or len(data)!=46:
        raise ValueError('missing or duplicate visits')
    first = [r for r in data if r['visit']=='1' and not r['excluded']]
    ninth = [r for r in data if r['visit']=='9' and not r['excluded']]
    if len(ninth)<20:
        raise ValueError('insufficient eligible cells')
    for cohort, rows in [('visit9',ninth), ('final',final)]:
        for r in rows:
            own = [t for t in first if t['cell']==r['cell']]
            train = [t for t in first if t['cell']!=r['cell']]
            if len(train)<20 or max(t['start'] for t in first)>=r['start']:
                raise ValueError('insufficient earlier training cells')
            if own and any(own[0][k]!=r[k] for k in ('suffix','storage')):
                raise ValueError('inconsistent nominal conditions')
            yield dict(cohort=cohort, cell=r['cell'], storage=r['storage'], suffix=r['suffix'],
                       n_train=len(train), short=float(r['pause_h'])<1.9,
                       actual=float(r['arrival_Wh']), **estimate(train,r),
                       own_first=float(own[0]['arrival_Wh']) if own else None)


def report(scores):
    for cohort in ('visit9','final','final_long'):
        rows = [r for r in scores if r['cohort']==cohort or
                (cohort=='final_long' and r['cohort']=='final' and not r['short'])]
        for storage in ('all','25','45'):
            for model in MODELS:
                keep = [r for r in rows if r[model] is not None and
                        (storage=='all' or r['storage']==storage)]
                if not keep:
                    continue
                e = [r[model]-r['actual'] for r in keep]
                yield dict(cohort=cohort, storage=storage, model=model, cells=len(e),
                           mae_Wh=mean(map(abs,e)), bias_Wh=mean(e),
                           max_over_Wh=max(0,max(e)), max_abs_Wh=max(map(abs,e)),
                           clipped=sum(r['clipped'] for r in keep) if model=='lookup' else None)


def decision(stats):
    all_cells = {r['model']: r for r in stats if r['cohort']=='visit9' and r['storage']=='all'}
    mae = all_cells['lookup']['mae_Wh']
    return dict(absolute=mae<.1, vs_linear=mae<=.8*all_cells['linear']['mae_Wh'],
                vs_assignment=mae<=.8*all_cells['assignment']['mae_Wh'],
                overestimate=all_cells['lookup']['max_over_Wh']<=.25)


def write(name, rows):
    save('voltage_'+name+'.csv',[{k:round(v,9) if isinstance(v,float) else v for k,v in row.items()}
                                  for row in rows])


def evaluate():
    ends = {r['cell']:r['end'] for r in table('calendar_pairs') if r['baseline']=='00_Init_CUs'}
    final = [dict(r,start=ends[r['cell']]) for r in table('arrival_cells')]
    predictions = list(predict(table('voltage_inputs'),final))
    stats = list(report(predictions))
    write('predictions',predictions)
    write('summary',stats)
    write('gate',[decision(stats)])


if __name__=='__main__':
    if len(sys.argv)>1:
        write('inputs',raw(Path(sys.argv[1])))
    evaluate()
