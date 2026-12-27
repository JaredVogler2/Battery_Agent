"""A16–A17. Separate observed eligibility at rest from retrospective data quality."""
import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import checkups
import cycling_energy as energy
import repeat_energy
import rollback
from sequence import valid
from voltage import table, voltage_models


def read_one(job):
    path, digest, cell, protocol = job
    row = energy.record(path,digest,cell,protocol,'cycling',integrated=True)
    return row, list(rollback.audit(path,row))


def extract(folder):
    hashes = checkups.manifest(folder)
    jobs = [(checkups.file_for(r,folder), hashes[r['path'][:-3]+'txt'], r['cell'], r['protocol'])
            for r in checkups.sample(0,None)]
    with ProcessPoolExecutor(max_workers=4) as pool:
        yield from pool.map(read_one, jobs)


def measurements(records,write):
    earlier = [r for r in table('cycling_inputs') if r['cohort']=='cycling']+table('repeat_inputs')
    known = {r['record']:r for r in earlier}
    fresh, checks = [], []
    for row, steps in records:
        name = row['record']
        integral = row.pop('integral_Wh')
        if name in known:
            for key, value in row.items():
                if str(round(value,9) if isinstance(value,float) else value)!=known[name][key]:
                    raise ValueError(('changed A12 or A13 input',name,key))
        else:
            fresh.append(row)
        if [r['step'] for r in steps]!=[11,12,17,18]:
            raise ValueError(('missing intervals',name))
        worst = max(steps,key=lambda r:r['delta_mAh'])
        checks.append(dict(record=name, integral_Wh=integral, intervals=sum(r['intervals'] for r in steps),
                           repeated_id=sum(r['repeated_id'] for r in steps),
                           steps_above_1mAh=sum(r['delta_mAh']>1 for r in steps),
                           peak_step=worst['step'],delta_mAh=worst['delta_mAh'],
                           delta_Wh=worst['delta_Wh'],dt_s=worst['dt_s'],
                           before_id=worst['before_id'],after_id=worst['after_id'],
                           before_state=worst['before_state'],after_state=worst['after_state']))
    energy.artifact('inputs',fresh,write,'availability')
    energy.artifact('checks',checks,write,'availability')


def inventory():
    fresh = table('availability_inputs')
    old = [r for r in table('cycling_inputs') if r['cohort']=='cycling']+table('repeat_inputs')
    all_rows = fresh + old
    for key in (lambda r:r['sha3_512'],lambda r:r['record'],lambda r:(r['cell'],r['start'])):
        if len(all_rows)!=818 or len(set(map(key,all_rows)))!=818:
            raise ValueError('duplicate or missing export')
    for rows, selected in [(fresh,checkups.sample(10,None)),(all_rows,checkups.sample(0,None))]:
        if Counter((r['cell'],r['protocol'],r['record']) for r in rows)!=Counter(
                (r['cell'],r['protocol'],Path(r['path']).stem+'.txt') for r in selected):
            raise ValueError('selection mismatch')
    checks = table('availability_checks')
    integral = {r['record']:float(r['integral_Wh']) for r in checks}
    if len(checks)!=818 or set(integral)!={r['record'] for r in all_rows}:
        raise ValueError('integration audit mismatch')
    dates = defaultdict(list)
    for r in all_rows:
        r['integral_Wh'] = integral[r['record']]
        dates[r['cell']].append((r['start'],r['end']))
    for cell, visits in dates.items():
        visits.sort()
        if any(stop>=start for (_,stop),(start,_) in zip(visits,visits[1:])):
            raise ValueError('overlap in '+cell)
    return fresh,all_rows


def forecast(pool,training,filtered):
    cutoff = max(r['end'] for r in training)
    fit = [r for r in training if valid(r,filtered)]
    priors = [r for r in pool if valid(r,filtered)]
    for r in sorted(pool,key=lambda x:(x['cell'],x['start'])):
        if r['start']<=cutoff or float(r['pause_h'])<1.9 or float(r['pause_abs_mAh'])>.01:
            continue
        if filtered and not 15<=float(r['discharge_C'])<=35:
            continue
        prior = energy.previous(priors,r)
        pred = voltage_models(fit,r)
        yield dict(cell=r['cell'],protocol=r['protocol'],record=r['record'],start=r['start'],
                   last_V=float(r['last_V']),excluded=r['excluded'],actual=float(r['arrival_Wh']),
                   integral_Wh=r['integral_Wh'],**pred,**energy.paired(fit,r,pred,prior))


def run(folder=None,write=False):
    if folder:
        measurements(extract(folder),write)
    fresh,archive = inventory()
    training = [r for r in table('cycling_inputs') if r['cohort']=='visit1']
    out = {k:[] for k in ('predictions','summary','coverage','decisions','full_gates')}
    for label, rows in [('remaining',fresh),('archive',archive)]:
        for filtered in (False,True):
            scenario = 'filtered' if filtered else 'all'
            tests = list(forecast(rows,training,filtered))
            common = dict(sample=label,scenario=scenario)
            out['predictions'].extend(dict(**common,**r) for r in tests)
            for timing in ('screened','rest'):
                keep = [r for r in tests if timing=='rest' or not r['excluded']]
                for target in ('counter','integral'):
                    actual = keep if target=='counter' else [dict(r,actual=r['integral_Wh']) for r in keep]
                    scores,coverage,decisions = repeat_energy.analyze(actual,label,scenario)
                    for k, records in [('summary',scores),('decisions',decisions)]:
                        out[k].extend(dict(eligibility=timing,target=target,**r) for r in records)
                    if target=='counter':
                        out['coverage'].extend(dict(eligibility=timing,**r) for r in coverage)
                    paired = [r for r in actual if r['prior']]
                    study = 'A16' if label=='remaining' and timing=='screened' and target=='counter' else 'A17'
                    gates = energy.gates(paired,'corrected',['lookup','previous'],study,scenario)
                    out['full_gates'].extend(dict(sample=label,eligibility=timing,target=target,**r)
                                             for r in gates)
    for name, records in out.items():
        energy.artifact(name,records,write,'availability')
    print('Checked forecast-time and retrospective rules across 503 remaining and 818 pooled files.')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--raw',type=Path)
    parser.add_argument('--write',action='store_true')
    args = parser.parse_args()
    run(args.raw,args.write)
