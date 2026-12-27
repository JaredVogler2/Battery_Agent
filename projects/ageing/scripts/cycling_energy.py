"""A09, A10 and A12. Transfer calendar calibration to cycling histories."""
import argparse
import csv
import io
import re
from collections import defaultdict
from datetime import datetime
from hashlib import sha3_512
from pathlib import Path
from statistics import mean

import arrival
import checkups
from audit import ROOT
from calendar_files import intermediate
from sequence import valid
from voltage import table, voltage_models


def artifact(name, rows, write, prefix='cycling'):
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=rows[0], lineterminator='\n')
    writer.writeheader()
    for row in rows:
        writer.writerow({k: round(v, 9) if isinstance(v, float) else v for k, v in row.items()})
    path = ROOT / (prefix + '_' + name + '.csv')
    if write:
        path.write_text(buf.getvalue())
    elif path.read_text() != buf.getvalue():
        raise ValueError('stale result ' + path.name)


def stamp(s):
    return datetime.strptime(s, '%d.%m.%Y %H:%M:%S').isoformat()


def record(path, digest, cell, protocol, cohort, *, integrated=False):
    if sha3_512(path.read_bytes()).hexdigest() != digest:
        raise ValueError('checksum ' + path.name)
    meta = {}
    with path.open(encoding='latin1') as stream:
        for line in stream:
            if line.startswith('~Time['):
                break
            key, _, value = line[1:].partition(':')
            meta[key] = value.strip()
    raw_cell = meta['Battery serial']
    matched = re.fullmatch(r'(?:MJBRe_?)?(\d{3})', raw_cell)
    if not matched or cell != 'MJBRe' + matched[1]:
        raise ValueError('identity ' + path.name)
    start, end = stamp(meta['Start of Test']), stamp(meta['End of Test'])
    if start >= end:
        raise ValueError('time order ' + path.name)
    channel, pause, steps = arrival.extract(path, raw_cell, 'final', start)
    ref, checks = arrival.audit(steps, cell, path.name)
    worst = max(max(r['mAh_error_pct'], r['Wh_error_pct']) for r in checks)
    reasons = []
    if pause['duration_h'] < 1.9:
        reasons.append('short pause')
    if worst > .5:
        reasons.append('integration')
    result = dict(cohort=cohort, cell=cell, protocol=protocol, record=path.name,
                start=start, end=end, channel=channel, plan=meta['Testplan'],
                pause_h=pause['duration_h'], pause_abs_mAh=pause['absolute_mAh'],
                last_V=pause['end_V'], discharge_C=steps[11]['start_C'],
                arrival_Wh=sum(steps[n]['Wh'] for n in (11, 12)), ref_Wh=ref['Wh'],
                max_error_pct=worst, sign_disagreement=any(s['sign_disagreement'] for s in checks),
                excluded='+'.join(reasons), sha3_512=digest)
    if integrated:
        result['integral_Wh'] = sum(steps[n]['integrated_Wh'] for n in (11,12))
    return result


def cycle_records(folder, sample):
    manifest = checkups.manifest(folder)
    for row in sample:
        file = checkups.file_for(row, folder)
        yield record(file, manifest[row['path'][:-3]+'txt'], row['cell'], row['protocol'], 'cycling')


def extract(folder):
    yield from cycle_records(folder, checkups.sample())
    expected = {r['record']:r for r in table('voltage_inputs')}
    for source, digest in intermediate(folder):
        path = folder / Path(source).parent.name / Path(source).name
        old = expected[path.name]
        new = record(path, digest, old['cell'], 'calendar', 'visit'+old['visit'])
        for key in ('last_V', 'arrival_Wh', 'discharge_C', 'pause_h'):
            if abs(float(old[key])-new[key]) > 1e-8:
                raise ValueError('A07 mismatch ' + path.name)
        if any(old[k] != new[k] for k in ('start','channel','excluded')):
            raise ValueError('A07 metadata ' + path.name)
        yield new


def previous(rows, target):
    earlier = [r for r in rows if r['cell'] == target['cell'] and r['end'] < target['start']]
    return max(earlier, key=lambda r:r['start'], default=None)


def paired(training, target, pred, prior):
    if not prior:
        return dict(prior='', prior_start='', prior_end='', prior_ref_Wh=None, days=None,
                    delta_mV=None, previous=None, scaled=None, corrected=None)
    if prior['end'] >= target['start'] or prior['cell'] != target['cell']:
        raise ValueError('invalid prior')
    fractions = [dict(t, arrival_Wh=float(t['arrival_Wh'])/float(t['ref_Wh'])) for t in training]
    factor = voltage_models(fractions, target)['lookup']
    predicted_prior = voltage_models(training, prior)['lookup']
    elapsed = datetime.fromisoformat(target['start']) - datetime.fromisoformat(prior['start'])
    actual_prior = float(prior['arrival_Wh'])
    reference = float(prior['ref_Wh'])
    return dict(prior=prior['record'], prior_start=prior['start'], prior_end=prior['end'],
                prior_ref_Wh=reference, days=elapsed.total_seconds()/86400,
                delta_mV=1000*(float(target['last_V'])-float(prior['last_V'])),
                previous=actual_prior, scaled=reference*factor,
                corrected=actual_prior+(pred['lookup']-predicted_prior))


def context(rows, target):
    peers = defaultdict(list)
    for r in rows:
        if r['protocol'] == target['protocol'] and r['cell'] != target['cell']:
            peers[r['cell']].append(float(r['arrival_Wh']))
    return mean(mean(v) for v in peers.values()) if peers else None


def predict(rows, filtered, cohorts=('later', 'all_dates', 'calendar10')):
    first = [r for r in rows if r['cohort']=='visit1']
    cutoff = max(r['end'] for r in first)
    training = [r for r in first if valid(r, filtered)]
    pool = [r for r in rows if r['cohort']=='cycling' and valid(r, filtered)]
    for cohort in cohorts:
        if cohort == 'calendar10':
            ends = {r['cell']:r['end'] for r in table('calendar_pairs') if r['baseline']=='00_Init_CUs'}
            prior_pool = [r for r in rows if r['cohort']=='visit9' and valid(r, filtered)]
            sample = [dict(r, start=ends[r['cell']], protocol='calendar', record=r['cell']+'_visit10')
                      for r in table('arrival_cells') if r['history']=='CU10'
                      and (not filtered or 15<=float(r['discharge_C'])<=35)]
        else:
            prior_pool = pool
            sample = [r for r in pool if cohort=='all_dates' or r['start']>cutoff]
        for r in sorted(sample, key=lambda x:(x['cell'], x['start'])):
            train = [t for t in training if t['cell'] != r['cell']]
            if len(train)<20:
                raise ValueError('insufficient calibration')
            pred = voltage_models(train, r)
            prev = previous(prior_pool, r)
            if cohort=='calendar10' and not prev:
                continue
            yield dict(scenario='filtered' if filtered else 'all', cohort=cohort,
                       cell=r['cell'], protocol=r['protocol'], record=r['record'], start=r['start'],
                       training_end=cutoff, n_train=len(train), actual=float(r['arrival_Wh']),
                       last_V=float(r['last_V']), **pred,
                       peers=context(sample, r) if cohort!='calendar10' else None,
                       **paired(train, r, pred, prev))


def metrics(rows, model):
    pairs = [(r[model]-r['actual'], r) for r in rows if r[model] is not None]
    if not pairs:
        return None
    errors = defaultdict(list)
    for e, r in pairs:
        errors[r['cell']].append(e)
    mae = {c:mean(map(abs, a)) for c,a in errors.items()}
    top, worst = max(pairs, key=lambda p:p[0])
    return dict(records=len(pairs), cells=len(errors), mae_Wh=mean(mae.values()),
                bias_Wh=mean(mean(a) for a in errors.values()), max_over_Wh=max(0, top),
                max_abs_Wh=max(abs(e) for e,_ in pairs), above_025=sum(e>.25 for e,_ in pairs),
                abs_above_025=sum(abs(e)>.25 for e,_ in pairs), worst_record=worst['record']), mae


def describe(rows, models, group, label):
    for key in models:
        scored = metrics(rows, key)
        if scored:
            stats, _ = scored
            reference, _ = metrics([r for r in rows if r[key] is not None], 'lookup')
            yield dict(**group, subset=label, model=key, **stats,
                       matched_lookup_mae=reference['mae_Wh'])


def gates(rows, who, checks, name, scenario):
    stats, own = metrics(rows, who)
    for key in checks:
        _, other = metrics(rows, key)
        if set(own)!=set(other):
            raise ValueError('unmatched cells')
        diff = [other[c]-own[c] for c in own]
        minimum = min((sum(diff)-x)/(len(diff)-1) for x in diff)
        size = stats['records'] >= (75 if name=='A09' else 45) and stats['cells']>=20
        accuracy = stats['mae_Wh'] < .1
        improvement = stats['mae_Wh'] <= .8*mean(other.values())
        reserve = stats['max_over_Wh'] <= .25
        stable = minimum>0
        yield dict(study=name, scenario=scenario, model=who, versus=key,
                   records=stats['records'], cells=len(own), cells_better=sum(x>1e-10 for x in diff),
                   cells_tied=sum(abs(x)<=1e-10 for x in diff),
                   reduction_pct=100*mean(diff)/mean(other.values()), min_loo_gain_Wh=minimum,
                   coverage=size, accuracy=accuracy, improvement=improvement, reserve=reserve,
                   passes=size and accuracy and improvement and reserve and (name not in ('A12','A13','A16','A17') or stable))


def report(predictions):
    output, decisions = [], []
    for scenario in ('all','filtered'):
        for cohort in ('later','all_dates','calendar10'):
            rows = [r for r in predictions if r['scenario']==scenario and r['cohort']==cohort]
            group = dict(scenario=scenario, cohort=cohort)
            full = ['lookup','linear','median','peers']
            paired_models = ['lookup','previous','scaled','corrected']
            pairs = [r for r in rows if r['prior']]
            if cohort!='calendar10':
                output.extend(describe(rows, full, group, 'all'))
                for flag in (True,False):
                    label = 'outside' if flag else 'inside'
                    output.extend(describe([r for r in rows if r['clipped']==flag], full, group, label))
                for protocol in sorted({r['protocol'] for r in rows}):
                    output.extend(describe([r for r in rows if r['protocol']==protocol], full, group, protocol))
                output.extend(describe([r for r in rows if r['actual']<=0], full, group, 'nonpositive'))
            output.extend(describe(pairs, paired_models, group, 'paired'))
            if cohort=='calendar10':
                continue
            for flag in (True,False):
                output.extend(describe([r for r in pairs if (r['days']<=90)==flag],
                                       paired_models, group, 'up_to_90d' if flag else 'over_90d'))
                output.extend(describe([r for r in pairs if (abs(r['delta_mV'])<=50)==flag],
                                       paired_models, group, 'up_to_50mV' if flag else 'over_50mV'))
            if cohort=='later':
                decisions.extend(gates(rows, 'lookup', ['linear','median'], 'A09', scenario))
                decisions.extend(gates(pairs, 'scaled', ['lookup','previous'], 'A10', scenario))
                decisions.extend(gates(pairs, 'corrected', ['lookup','previous'], 'A12', scenario))
    return output, decisions


def run(folder=None, write=False):
    if folder:
        artifact('inputs', list(extract(folder)), write)
    rows = table('cycling_inputs')
    cells = {r['cell'] for r in rows if r['cohort']=='cycling'}
    initial = {r['cell'] for r in rows if r['cohort']=='visit1'}
    if (len(rows)!=178 or len(cells)!=33 or len(initial)!=24 or initial & cells
            or len({r['record'] for r in rows})!=len(rows)):
        raise ValueError('cohort mismatch')
    predictions = [r for f in (False,True) for r in predict(rows, f)]
    summary, decisions = report(predictions)
    artifact('predictions', predictions, write)
    artifact('summary', summary, write)
    artifact('gates', decisions, write)
    print('Checked 132 sampled cycling exports and 46 calendar inputs.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--raw', type=Path)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    run(args.raw, args.write)
