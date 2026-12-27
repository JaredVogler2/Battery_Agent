"""A27. Retrospective energy accounting versus voltage at rest."""
from collections import defaultdict
from itertools import groupby
from statistics import mean
import sys

from cycling_energy import artifact, metrics
from voltage import table

METHODS = ('voltage','slow','half','prior_pulses','two_rate')


def budget(events, slow, half, prior):
    """Emit forecasts before accumulating the upcoming pulse, with no clipping."""
    totals = dict(slow=slow, half=half, prior_pulses=prior, two_rate=slow+(half-slow)*19/9)
    delivered = 0.
    for j, event in enumerate(events, 1):
        if int(event['pulse'])!=j or float(event['pulse_Wh'])<=0:
            raise ValueError('review pulse order or sign')
        yield dict(prefix_Wh=delivered, **{k:w-delivered for k,w in totals.items()})
        delivered += float(event['pulse_Wh'])


def comparison():
    for series, prefix in [('intermittent','rate_change'), ('chemistry','chemistry')]:
        def key(r):
            return (r.get('model','CY'), int(r['chamber']), r['cell'])
        refs = {r['record']:r for r in table(prefix+'_reference')}
        earlier = {key(r):r for r in table(series+'_tests')}
        estimates = {(key(r),r['pulse']):float(r['extrapolated'])
                     for r in table(prefix+'_predictions')}
        events = defaultdict(list)
        for r in table(series+'_inputs'):
            events[key(r),r['rate']].append(r)
        for k, test in earlier.items():
            model,t,cell = k
            half = float(refs[test['record']]['half_Wh'])
            slow = float(test['slow_Wh'])
            before = events[k,'0.1C']
            target = events[k,'1C']
            if float(before[-1]['time_h'])>=float(target[0]['time_h']):
                raise ValueError('check preceding sequence')
            prior = float(before[0]['actual'])
            initial = float(target[0]['actual'])
            for r, pred in zip(target, budget(target,slow,half,prior), strict=True):
                actual = float(r['actual'])
                if abs(actual+pred['prefix_Wh']-initial)>3e-8:
                    raise ValueError('cumulative energy disagreement')
                yield dict(model=model,chamber=t,cell=cell,pulse=r['pulse'],
                           record=f"{model}_{cell}_{t}_{r['pulse']}",actual=actual,
                           voltage=estimates[k,r['pulse']],**pred)


def summary(rows):
    for (model,t), vals in groupby(sorted(rows,key=lambda r:(r['model'],r['chamber'])),
                                   key=lambda r:(r['model'],r['chamber'])):
        tests = list(vals)
        _, peer = metrics(tests, 'voltage')
        if len(peer)!=4:
            raise ValueError('expected four records per chamber')
        for method in METHODS:
            stats, losses = metrics(tests, method)
            # Adverse independent sign of proportional error on delivered Wh.
            stressed = [dict(r, error=abs(r[method]-r['actual'])+.01*r['prefix_Wh'])
                        for r in tests] if method!='voltage' else []
            yield dict(model=model,chamber=t,method=method,**stats,
                       wins=sum(losses[c]<peer[c] for c in losses) if method!='voltage' else '',
                       negative=sum(r[method]<0 for r in tests),
                       max_abs_1pct_Wh=max((r['error'] for r in stressed),default=''),
                       mae_1pct_Wh=mean(mean(r['error'] for r in stressed if r['cell']==c)
                                        for c in losses) if stressed else '')


def run(write=False):
    rows = list(comparison())
    artifact('predictions',rows,write,'energy_budget')
    artifact('summary',list(summary(rows)),write,'energy_budget')
    print('Checked',len(rows),'forecasts using energy delivered before the target pulse.')


if __name__=='__main__':
    run('--write' in sys.argv)
