"""Compare preread current-step calibrations, matched windows and peak scans."""
import argparse
import csv
from statistics import mean, median
from extract import HERE, jumps, report


def read(name):
    with (HERE/(name+'.csv')).open() as f:
        for row in csv.DictReader(f):
            yield {k: (s if k in ('run','paired','method','calibration','group','status','selection') or s=='none' or not s else float(s))
                   for k, s in row.items()}


def evaluate(row, method):
    a, b, c, d = (row[k] for k in ('outer_before','inner_before','inner_after','outer_after'))
    if row.get('spacing_s'):
        raw = [b-c, 1.5*(b-c)+.5*(d-a)]
    else:
        raw = jumps(a,b,c,d, 1 if row.get('run') == 'B5' else 10)
    return raw[method == 'joint'], (b+c)/2


def cal_evidence():
    for mode in ('pair', 'joint'):
        for row in read('pulses'):
            score, _ = evaluate(row, mode)
            yield dict(method=mode, seconds=row['seconds'], change_A=row['delta_A'],
                       z_mOhm=1000*score/row['delta_A'])


def calibration(rows):
    """B2 shunt standard and B4 independent pulse transfer."""
    val = {}
    for method in ('pair','joint'):
        z = [r['z_mOhm'] for r in cal_evidence() if r['method']==method]
        val[method, 'B4', 0] = median(z)
        for r in rows:
            if standard(r) and r['shift'] == 0:
                x, v = evaluate(r, method)
                # Long test uses the original coefficient in mV per 100 mS.
                val[method,'B2',r['spacing_s']] = x*1000 if r['spacing_s'] else x*10000/v
    return val


def standard(r):
    return r['run']=='B2' and r['ohm']==10 and r['sign']==1


def trial(rows):
    z = calibration(rows)
    for r in rows:
        for method in ('pair', 'joint'):
            x, v = evaluate(r, method)
            step = r['spacing_s']
            for ref in (('B2',) if step else ('B2','B4')):
                scale = z[method, ref, step]
                measured = x*1e5/scale if step else x*1e6/v/scale
                run = r['run']
                target = 0 if run=='B4' else 1000*r['sign']/r['ohm']
                criterion = 5 if run in ('B2','B5') else 50
                positive = abs(measured) >= criterion
                correct = (measured*target>0 and positive) if target else not positive
                eligible = bool(r['eligible'])
                yield dict(run=run, paired=r['paired'], ohm=r['ohm'], sign=r['sign'],
                           spacing_s=step, shift=r['shift'], method=method, calibration=ref,
                           mV=x*1000, voltage_V=v, nominal_mS=target, supported=int(eligible),
                           estimate_mS=measured if eligible else '', error_mS=measured-target if eligible else '',
                           matches=int(eligible and correct), first_standard=int(standard(r)))


def scores(trials):
    groups = {}
    for r in trials:
        if r['first_standard']:
            continue
        group = {'B2':'rest', 'B5':'rest', 'B4':'blank'}.get(r['run'], 'dynamic')
        ident = (group, r['spacing_s'], r['shift'], r['method'], r['calibration'])
        groups.setdefault(ident, []).append(r)
    for (group, step, shift, method, ref), rows in sorted(groups.items()):
        errors = [r['error_mS'] for r in rows if r['supported']]
        yield dict(group=group, spacing_s=step, shift=shift, method=method, calibration=ref,
                   eligible=len(errors), total=len(rows), matches=sum(r['matches'] for r in rows),
                   mae_mS=mean(map(abs,errors)) if errors else '', worst_mS=max(map(abs,errors),default=''))


def candidates(rows):
    peaks = list(read('peaks'))
    for method in ('pair', 'joint'):
        for run in ('B2','B5','B3a','B3b','B4'):
            arr = [p for p in peaks if p['run']==run and p['method']==method]
            labels = [] if run=='B4' else [r for r in rows if r['run']==run and
                                          r['shift']==0 and not r['spacing_s']]
            matches = []
            for r in labels:
                opt = [p for p in arr if abs(p['seconds']-r['seconds'])<=3 and p['mV']*r['sign']>0]
                if len(opt)>1:
                    raise ValueError('matching ambiguity')
                matches.append((r, opt[0] if opt else None))
            yield method, run, arr, matches


def detection(rows):
    for method, run, arr, matches in candidates(rows):
        for threshold in (.2,.25,.5,1.,2.,3.,4.,10.):
            accepted = [p for p in arr if abs(p['mV'])>=threshold]
            true = [p for _, p in matches if p and p in accepted]
            other = [p for p in accepted if p not in true]
            yield dict(method=method, run=run, threshold_mV=threshold, edges=len(matches),
                       found=len(true), unmatched=len(other), missed=len(matches)-len(true),
                       largest_extra_mV=max((abs(p['mV']) for p in other),default=''))


def alerts(rows):
    z = calibration(rows)
    for method, run, arr, matches in candidates(rows):
        for r, p in matches:
            yield dict(method=method, run=run, ohm=r['ohm'], sign=r['sign'],
                       reported_s=r['seconds'], peak_s=p['seconds'] if p else '',
                       delta_s=p['seconds']-r['seconds'] if p else '',
                       peak_mV=p['mV'] if p else '', accepted=int(bool(p and abs(p['mV'])>=1)),
                       B4_mS=p['mV']*1000/p['V']/z[method,'B4',0] if p else '')


def inferred(rows, trials):
    voltage = list(read('exposure'))
    peak_rows = list(alerts(rows))
    for r in voltage:
        for method in ('pair','joint'):
            def sel(x):
                return (r['run'], r['ohm'], method)==(x['run'], x['ohm'], x['method'])
            u = {t['sign']:t['estimate_mS'] for t in trials if sel(t) and t['spacing_s']==0 and
                 t['shift']==0 and t['calibration']=='B4' and t['supported']}
            p = {v['sign']: v['B4_mS'] for v in peak_rows if sel(v) and v['accepted']}
            expected = r['Vh']*1000/r['ohm']
            yield dict(run=r['run'], ohm=r['ohm'], method=method, nominal_mAh=expected,
                       opening_mAh=-r['Vh']*u[-1] if -1 in u else '',
                       closing_mAh=r['Vh']*u[1] if 1 in u else '',
                       balanced_mAh=r['Vh']*(u[1]-u[-1])/2 if len(u)==2 else '',
                       accepted_pair_mAh=r['Vh']*(p[1]-p[-1])/2 if len(p)==2 else '')


def tables():
    known = list(read('known'))
    trials = list(trial(known))
    return dict(impedance=list(cal_evidence()), estimates=trials, scores=list(scores(trials)),
                events=list(alerts(known)), scans=list(detection(known)), charge=list(inferred(known,trials)))


if __name__=='__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--write', action='store_true')
    args = ap.parse_args()
    for label, records in tables().items():
        report(label, records, args.write)
