"""A13. Repeat the voltage-change comparison on separate cycling histories."""
import argparse
from collections import Counter
from pathlib import Path
from statistics import median

from checkups import sample
from cycling_energy import artifact, cycle_records, gates, metrics, predict
from voltage import table


def check_split(old, new):
    for key in (lambda r: r['record'], lambda r: r['sha3_512'], lambda r: (r['cell'],r['start'])):
        if len(set(map(key, old + new))) != len(old) + len(new):
            raise ValueError('overlapping records')
    for group, selected in [(old,sample()), (new,sample(4,10))]:
        expected = Counter((Path(r['path']).stem+'.txt', r['cell'], r['protocol']) for r in selected)
        actual = Counter((r['record'], r['cell'], r['protocol']) for r in group)
        if actual != expected:
            raise ValueError('incorrect record selection')


def analyze(rows, origin, scenario):
    pairs = [r for r in rows if r['prior']]
    small = [r for r in pairs if abs(r['delta_mV']) <= 50]
    large = [r for r in pairs if abs(r['delta_mV']) > 50]
    stable = [r for r in pairs if abs(r['delta_mV']) <= 40]

    def group(label, keep, protocol='all'):
        return dict(sample=origin, scenario=scenario, subset=label, protocol=protocol,
                    tests=len(rows), pairs=len(pairs), records=len(keep),
                    cells=len({r['cell'] for r in keep}), median_days=median(r['days'] for r in keep),
                    uncertain=sum(40 < abs(r['delta_mV']) <= 60 for r in keep),
                    no_change=sum(abs(r['corrected']-r['previous']) < 1e-10 for r in keep),
                    max_change_Wh=max(abs(r['corrected']-r['previous']) for r in keep))

    scores, counts = [], []
    for label, keep in [('paired',pairs), ('up_to_50mV',small), ('over_50mV',large), ('up_to_40mV',stable)]:
        if not keep:
            continue
        counts.append(group(label, keep))
        for protocol in sorted({r['protocol'] for r in keep}):
            counts.append(group(label, [r for r in keep if r['protocol']==protocol], protocol))
        _, comparator = metrics(keep, 'previous')
        for model in ('lookup','previous','scaled','corrected'):
            stats, losses = metrics(keep, model)
            diff = [comparator[c]-losses[c] for c in comparator]
            scores.append(dict(sample=origin, scenario=scenario, subset=label, model=model,
                               **stats, wins_vs_previous=sum(x>1e-10 for x in diff),
                               ties_vs_previous=sum(abs(x)<=1e-10 for x in diff)))
    by_model = {(r['subset'],r['model']):r for r in scores}
    decisions = []
    for key in ('corrected','previous'):
        stats = by_model['up_to_50mV',key]
        size = len(small)>=50 and stats['cells']>=20 and 2*len(small)>=len(pairs)
        accuracy = stats['mae_Wh']<.05
        extreme = stats['max_abs_Wh']<=.25
        separation = len(large)>=10 and by_model['over_50mV',key]['abs_above_025']>=1
        decisions.append(dict(sample=origin, scenario=scenario, model=key, coverage=size,
                              accuracy=accuracy, absolute_limit=extreme, larger_errors=separation,
                              small_pass=size and accuracy and extreme,
                              separated=size and accuracy and extreme and separation))
    return scores, counts, decisions


def run(folder=None, write=False):
    if folder:
        artifact('inputs', list(cycle_records(folder, sample(4, 10))), write, 'repeat')
    data = table('cycling_inputs')
    first = [r for r in data if r['cohort']=='visit1']
    old = [r for r in data if r['cohort']=='cycling']
    new = table('repeat_inputs')
    check_split(old, new)
    output = {k:[] for k in ('predictions', 'summary', 'coverage', 'decisions', 'full_gates')}
    for filtered in (False,True):
        scenario = 'filtered' if filtered else 'all'
        for origin, sample_rows in [('A12',old), ('A13',new)]:
            rows = list(predict(first + sample_rows, filtered, ('later',)))
            results = analyze(rows, origin, scenario)
            for name, result in zip(('summary', 'coverage', 'decisions'), results, strict=True):
                output[name].extend(result)
            if origin=='A13':
                output['predictions'].extend(rows)
                pairs = [r for r in rows if r['prior']]
                output['full_gates'].extend(gates(pairs, 'corrected', ['lookup','previous'], 'A13', scenario))
    for key, values in output.items():
        artifact(key, values, write, 'repeat')
    print('Checked separate histories from 132 and 183 cycling records.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--raw', type=Path)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    run(args.raw, args.write)
