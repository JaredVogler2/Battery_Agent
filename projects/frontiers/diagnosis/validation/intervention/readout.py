"""Compare the fixed voltage-only readout with references using additional channels."""
from statistics import median
from comparison import SLOTS, truth, read, run, table, score, grouped
from voltage import readout, interval


def combine(refs, row, ma):
    r = {k: median(a[k] for a in refs) if all(a[k] for a in refs) else None
         for k in ('hour', 'rounded', 'anchor', 'h', 'D', 'aligned_D', 'last', 'first')}
    def apply(key):
        if row[key] and r[key]:
            return readout(r[key], row[key], ma)
    return dict(voltage=apply('hour'), rounded=apply('rounded'), end=apply('h'),
                integral=(r['hour']-row['hour'])*ma/row['vh']
                if apply('hour') is not None else None,
                event=apply('anchor'), meter=(r['D']-row['D'])/row['J']
                if row['J'] and r['D'] else None,
                aligned=(r['aligned_D']-row['aligned_D'])/row['aligned_J'],
                uniform_last=apply('last'), uniform_first=apply('first'))


def estimates():
    data = {(int(r['cell']), int(r['cycle'])):
            {k: float(x) if x else None for k, x in r.items()}
            for r in read('intervention/markers.csv')}
    full = {(int(r['cell']), 1+2*SLOTS.index(int(r['slot']))+int(r['shunt'])):
            float(r['net_mAh'])/float(r['volt_hours'])
            for r in read('features.csv') if r['status']=='ok'}
    for c in sorted({c for c, _ in data}):
        group = '811' if c < 53 else 'pilot' if c == 53 else '523'
        ma = 720. if c < 53 else 640.
        for start in (2, 6):
            for n in range(start, 29):
                row = data[c, n]
                refs = [data[c, i] for i in range(1, start, 2)]
                kind = 'ordinary' if n % 2 else 'strong' if n >= 20 else 'weak'
                yield dict(group=group, first_test=start, kind=kind, cell=c, cycle=n,
                           truth=truth(n), **combine(refs, row, ma), both=full[c, n])


def budgets(data):
    for key, rows in grouped([r for r in data if r['first_test']==2], ('group',)):
        ma = 720 if key['group']=='811' else 640
        k = ma/3.7
        bound = max(abs((k+r['voltage'])/(k+r['truth'])-1) for r in rows)
        for name, e in [('stress', .01), ('stress', .02), ('stress', .05), ('fitted', bound)]:
            outside, cross, false, empty = 0, 0, 0, 0
            for r in rows:
                region = interval(1+r['voltage']/k, 1., ma, e)
                if region is None:
                    empty += 1
                    outside += 1
                    continue
                lo, hi = region
                outside += int(not lo-1.e-9 <= r['truth'] <= hi+1.e-9)
                cross += int(lo > 10.)
                false += int(lo > 10. and r['truth'] <= 10.)
            yield dict(**key, assumption=name, error=e, n=len(rows), empty=empty,
                       label_outside=outside, lower_gt10=cross, false_gt10=false)


def report():
    data = list(estimates())
    rows = list(score(data, ('group', 'first_test', 'kind'), 'voltage'))
    return {'readout': table(data), 'readout_scores': table(rows),
            'clock_bounds': table(list(budgets(data)))}


if __name__ == '__main__':
    run(report())
