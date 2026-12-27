"""A31–A32. Timing comparison on A123 HPPC visits."""
from collections import defaultdict
from statistics import mean
import sys

from cycling_energy import artifact
from rest_bounds import pairs, certificate
from rest_transfer import point, neighbors, READINGS
from voltage import table

METHODS = ('early','last','paired','index','mean')
TARGETS = ('actual','integral_Wh','main_Wh')


def load():
    rows = table('a123_audit')
    checks = {r['record']:r for r in rows if not r['duplicate_of']}
    if len(rows)!=118 or len(checks)!=114 or len({r['body_sha256'] for r in rows})!=114:
        raise ValueError('changed A123 archive')
    visits = defaultdict(list)
    for r in table('a123_inputs'):
        test = checks[r['record']]
        batch = visits[r['record']]
        if (r['cell']!=test['cell'] or int(r['pulse'])!=len(batch)+1 or
                abs(float(r['first_s'])-10)>.25 or abs(float(r['end_s'])-1800)>1):
            raise ValueError('pause identity')
        batch.append(r)
    last = {}
    for r in sorted(checks.values(),key=lambda a:a['start']):
        if (r['start']>=r['end'] or last.get(r['cell'],'')>=r['start']
                or len(visits[r['record']])!=int(r['rests'])):
            raise ValueError('overlap or missing pauses '+r['record'])
        last[r['cell']] = r['end']
    return checks, visits


def matches(checks):
    start = [r for r in checks.values() if r['cycle']=='0']
    if len(start)!=3 or len({r['cell'] for r in start})!=3:
        raise ValueError('missing initial tests')
    for test in start:
        yield 'initial',test,[x for x in start if x['cell']!=test['cell']]
    for scenario in ('latest','fixed','meter','inclusive'):
        for test in sorted(checks.values(),key=lambda a:a['start']):
            def eligible(r):
                valid = int(r['rests'])>=3 and r['negative_step']==r['backwards']=='0'
                complete = r['complete']=='True' and not r['messages'] and r['flagged_rows']=='0'
                return (valid and (scenario=='inclusive' or complete) and
                        (scenario!='meter' or r['meter_ok']=='True'))
            if not eligible(test) or test['cycle']=='0':
                continue
            prior = [x for x in checks.values() if x['cell']==test['cell'] and
                     x['end']<test['start'] and eligible(x)]
            if scenario=='fixed':
                prior = [x for x in prior if x['cycle']=='0']
            if prior:
                yield scenario,test,[max(prior,key=lambda r:r['end'])]


def compare(test, donors, outcome):
    if not donors or any(d[0]['record']==test[0]['record'] for d in donors):
        raise ValueError('donor overlap')
    knots = {m:[[(point(r,m),float(r[outcome])) for r in d] for d in donors] for m in READINGS}
    unconditional = mean(mean(float(r[outcome]) for r in d) for d in donors)
    for j,r in enumerate(test):
        estimates = {m:neighbors(knots[m],point(r,m)) for m in READINGS}
        position = mean(float(d[j][outcome]) if j<len(d) else 0. for d in donors)
        yield dict(pulse=j+1,truth=float(r[outcome]),**estimates,index=position,mean=unconditional)


def predictions(checks, visits):
    for scenario,test,refs in matches(checks):
        rows, donors = visits[test['record']], [visits[r['record']] for r in refs]
        changed = any(len(d)!=len(rows) for d in donors)
        for outcome in TARGETS:
            if outcome!='actual' and scenario not in ('initial','latest'):
                continue
            for r in compare(rows,donors,outcome):
                yield dict(scenario=scenario,outcome=outcome,cell=test['cell'],cycle=test['cycle'],
                           record=test['record'],prior='|'.join(x['record'] for x in refs),
                           changed=changed,**r)


def scores(rows):
    groups = defaultdict(list)
    for r in rows:
        groups[r['scenario'],r['outcome'],'all'].append(r)
        if r['outcome']=='actual':
            groups[r['scenario'],r['outcome'],r['cell']].append(r)
            if r['scenario']=='latest':
                groups['latest',r['outcome'],'changed' if r['changed'] else 'same'].append(r)
    for (scenario,outcome,subset),group in groups.items():
        def by_cell(method, absolute=True):
            errors = defaultdict(lambda:defaultdict(list))
            for r in group:
                e = r[method]-r['truth']
                errors[r['cell']][r['record']].append(abs(e) if absolute else e)
            return {c:mean(mean(v) for v in cells.values()) for c,cells in errors.items()}
        control = by_cell('last')
        for method in METHODS:
            losses = by_cell(method)
            mae = mean(losses.values())
            wins = sum(x<control[c]-1e-10 for c,x in losses.items())
            worst = max(group,key=lambda r:abs(r[method]-r['truth']))
            visits = len({r['record'] for r in group})
            peak = max(0,max(r[method]-r['truth'] for r in group))
            size = len(control)==3 and (scenario=='initial' or visits>=30)
            yield dict(scenario=scenario,outcome=outcome,subset=subset,method=method,
                       cells=len(losses),visits=visits,rests=len(group),wins=wins,
                       mae_Wh=mae,bias_Wh=mean(by_cell(method,False).values()),
                       same_index=sum(abs(r[method]-r['index'])<1e-9 for r in group),
                       same_last=sum(abs(r[method]-r['last'])<1e-9 for r in group),
                       max_abs_Wh=abs(worst[method]-worst['truth']),max_over_Wh=peak,
                       above_025=sum(r[method]-r['truth']>.25 for r in group),
                       worst=worst['record']+'_'+str(worst['pulse']),
                       passes=(size and mae<=.8*mean(control.values()) and wins>=2 and peak<=.25)
                       if method=='early' and subset=='all' else '')


def bounds(visits):
    for record,rows in visits.items():
        if len(rows)<3:
            continue
        for method,times in READINGS.items():
            cases = list(pairs(rows,1,times))
            for mv in (0,1,5):
                yield dict(record=record,method=method,mV=mv,**certificate(cases,1,mv))


def run(write=False):
    checks, visits = load()
    forecasts = list(predictions(checks,visits))
    for name, rows in [('predictions',forecasts),('summary',list(scores(forecasts))),
                       ('bounds',list(bounds(visits)))]:
        artifact(name,rows,write,'a123')
    print('Checked initial, chronological and sensitivity results for three A123 serials.')


if __name__=='__main__':
    run('--write' in sys.argv)
