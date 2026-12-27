"""Compare signed pre-recharge energy with second reference discharges (A06)."""
import csv
from datetime import datetime
from hashlib import sha3_512
from itertools import groupby
from math import isfinite
from pathlib import Path
import re
from statistics import mean, median
import sys

from audit import ROOT, save
from calendar_files import initial, sources


def step(rows, command):
    """Right-endpoint integration on each step clock. Positive means delivered."""
    ah = wh = last_t = 0.
    absolute_ah = 0.
    for i, row in enumerate(rows):
        if row[4] != command:
            raise ValueError('unexpected command')
        t, v, current, q, e, temp = (float(row[j]) for j in (2, 5, 6, 10, 13, 14))
        if not all(map(isfinite, (t, v, current, q, e, temp))) or t < last_t:
            raise ValueError('invalid sample or step clock')
        if i == 0:
            first_v, first_temp = v, temp
        dq = -(t - last_t) * current
        ah += dq
        absolute_ah += abs(dq)
        wh += dq * v
        last_t = t
    if not last_t:
        raise ValueError('empty or zero-duration step')
    return dict(duration_h=t, start_V=first_v, end_V=v, start_C=first_temp,
                mAh=-1000*q, Wh=-e, integrated_mAh=1000*ah, integrated_Wh=wh,
                absolute_mAh=absolute_ah*1000)


def extract(path, cell, visit, stamp):
    """Read the initial pause, arrival discharge and second full discharge."""
    with path.open(encoding='latin1') as stream:
        meta = {}
        for line in stream:
            if line.startswith('~Time['):
                cols = line.rstrip().split('\t')
                if [cols[j] for j in (2,3,4,5,6,10,13,14)] != [
                        't-Step[h]','Line','Command','U[V]','I[A]','Ah-Step','Wh-Step','T1[°C]']:
                    raise ValueError('unexpected columns')
                break
            k, _, v = line[1:].partition(':')
            meta[k] = v.strip()
        if meta['Battery serial'].removeprefix('MJBRe') != cell.removeprefix('MJBRe'):
            raise ValueError('serial mismatch')
        if datetime.strptime(meta['Start of Test'], '%d.%m.%Y %H:%M:%S') != datetime.fromisoformat(stamp):
            raise ValueError('visit mismatch')
        groups = groupby(csv.reader(stream, delimiter='\t'), lambda row:int(row[3]))
        phase = [10,11,12,14,15,16,17,18,19,14,15,16,17,18]
        records = {}
        i = 0
        for n, rows in groups:
            if i == 0 and n < 10:
                if any(r[4] != 'CalcOnce' for r in rows):
                    raise ValueError('unexpected prior intervention')
                continue
            if n != phase[i]:
                raise ValueError(f'unexpected step {n} in {path.name}')
            if i == 0:
                pause = step(rows,'Pause')
                if pause['absolute_mAh'] > .01:
                    raise ValueError('current during arrival pause')
            elif (visit == 'final' and n in (11,12)) or i >= 12:
                records[n] = step(rows,'Discharge')
            i += 1
            if i == len(phase):
                return meta['Testchannel'], pause, records
        raise ValueError('incomplete check-up')


def audit(records, cell, visit):
    """Compare steps individually with the full discharge as error denominator."""
    ref = {u:sum(records[n][u] for n in (17,18)) for u in ('mAh','Wh')}
    if min(ref.values()) <= 0:
        raise ValueError('nonpositive reference')
    checks = []
    for n, r in records.items():
        errors = {u:100*abs(r[u]-r['integrated_'+u])/ref[u] for u in ref}
        sign = any(r[u]*r['integrated_'+u] < 0 for u in ref)
        checks.append(dict(cell=cell, visit=visit, step=n, **r,
                           mAh_error_pct=errors['mAh'], Wh_error_pct=errors['Wh'],
                           sign_disagreement=sign, over_tolerance=max(errors.values()) > .5))
    return ref, checks


def verified(folder):
    paths = {}
    for source, digest in initial(folder)+sources(folder):
        f = Path(source)
        key = f.parent.name
        if key not in ('00_Init_CUs','10_CheckUp'):
            continue
        cell = re.search(r'MJBRe\d{3}',f.name)[0]
        local = folder/f.name if key == '10_CheckUp' else folder/key/f.name
        if (cell,key) in paths or sha3_512(local.read_bytes()).hexdigest() != digest:
            raise ValueError(local)
        paths[cell,key] = local
    return paths


def fractions(available, base, final):
    pct = 100*available['Wh']/final['Wh']
    return dict(arrival_charge_pct=100*available['mAh']/final['mAh'],
                arrival_pct=pct, retention_pct=100*final['Wh']/base['Wh'],
                near_1=abs(pct)<=1, near_5=abs(pct)<=5)


def measure(folder):
    paths = verified(folder)
    with (ROOT/'calendar_pairs.csv').open() as f:
        pairs = [r for r in csv.DictReader(f) if r['baseline']=='00_Init_CUs']
    if len(pairs) != 35 or len({r['cell'] for r in pairs}) != len(pairs):
        raise ValueError('unexpected primary cohort')
    cells, steps = [], []
    for row in pairs:
        cell = row['cell']
        baseline = paths[cell,'00_Init_CUs']
        final = paths[cell,'10_CheckUp']
        if (row['suffix'] != baseline.stem.split('_')[-1]
                or 'Calendar'+row['storage']+'Cel' not in final.name
                or row['history'] != ('NoCU' if 'NoCU' in final.name else 'CU10')):
            raise ValueError('stratum mismatch')
        _, _, start = extract(baseline,cell,'initial',row['start'])
        channel, pause, end = extract(final,cell,'final',row['end'])
        if row.get('final_tester',channel.split()[0]) != channel.split()[0]:
            raise ValueError('tester mismatch')
        a, qa = audit(start,cell,'initial')
        b, qb = audit(end,cell,'final')
        steps.extend(qa+qb)
        if max(abs(a['mAh']-float(row['initial2'])), abs(b['mAh']-float(row['final2']))) > 1e-5:
            raise ValueError('mismatch with A05 second discharge')
        delivered = {u:sum(end[k][u] for k in (11,12)) for u in ('mAh','Wh')}
        cells.append(dict(cell=cell,storage=row['storage'],suffix=row['suffix'],history=row['history'],
                          tester=channel.split()[0],channel=channel,pause_h=pause['duration_h'],
                          first_V=pause['start_V'],last_V=pause['end_V'],discharge_C=end[11]['start_C'],
                          arrival_mAh=delivered['mAh'],arrival_Wh=delivered['Wh'],
                          initial2_mAh=a['mAh'],final2_mAh=b['mAh'],initial2_Wh=a['Wh'],final2_Wh=b['Wh'],
                          **fractions(delivered,a,b),
                          flagged_steps=sum(r['over_tolerance'] for r in qa+qb)))
    return cells, steps


def groups(rows):
    for name, subset in [('all',rows), ('921',[r for r in rows if r['tester']=='921']),
                         ('four_hour',[r for r in rows if abs(r['pause_h']-4)<1/3600])]:
        for storage, suffix in sorted({(r['storage'],r['suffix']) for r in rows}):
            yield name, storage, suffix, [r for r in subset if (r['storage'],r['suffix'])==(storage,suffix)]


def tables(rows):
    details, contrasts = [], []
    for name, storage, suffix, subset in groups(rows):
        common = dict(scenario=name,storage=storage,suffix=suffix)
        diff = common.copy()
        for arm in ('CU10','NoCU'):
            matched = [r for r in subset if r['history']==arm]
            diff['n_'+arm] = len(matched)
            for k in ('arrival_pct','retention_pct'):
                diff[k+'_'+arm] = mean(r[k] for r in matched) if matched else None
            if matched:
                details.append(dict(**common, history=arm, n=len(matched),
                                    mean_arrival_Wh=mean(r['arrival_Wh'] for r in matched),
                                    mean_arrival_pct=diff['arrival_pct_'+arm],
                                    mean_retention_pct=diff['retention_pct_'+arm],
                                    near_1=sum(r['near_1'] for r in matched),
                                    near_5=sum(r['near_5'] for r in matched)))
        for k in ('arrival_pct','retention_pct'):
            diff[k+'_diff_pp'] = (diff[k+'_CU10']-diff[k+'_NoCU']
                                   if diff['n_CU10'] and diff['n_NoCU'] else None)
        contrasts.append(diff)
    return details, contrasts


def summarize(contrasts):
    for scenario in ('all','921','four_hour'):
        for minimum in (10,50):
            keep = [r for r in contrasts if r['scenario']==scenario and int(r['suffix'])>=minimum
                    and r['arrival_pct_diff_pp'] is not None]
            for k in ('arrival_pct','retention_pct'):
                values = [r[k+'_diff_pp'] for r in keep]
                yield dict(scenario=scenario, min_suffix=minimum, metric=k, strata=len(keep),
                           mean_diff_pp=mean(values), median_diff_pp=median(values),
                           min_diff_pp=min(values), max_diff_pp=max(values), negative=sum(v<0 for v in values))


def main(folder):
    cells, steps = measure(folder)
    details, contrasts = tables(cells)
    for name, data in [('cells',cells), ('checks',steps), ('groups',details),
                       ('contrasts',contrasts), ('summary',list(summarize(contrasts)))]:
        save('arrival_'+name+'.csv', [{k:round(v,9) if isinstance(v,float) else v
                                      for k,v in row.items()} for row in data])


if __name__=='__main__':
    main(Path(sys.argv[1]))
