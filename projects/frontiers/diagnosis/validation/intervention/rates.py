"""Contrasts on the CALCE type 3 archived discharges."""
from itertools import combinations
from statistics import median

from comparison import read, table, run, grouped, divide
from rate_source import AMPS


def weights(amps):
    """Contrast eliminates an intercept, or intercept and linear rate."""
    if len(amps) == 2:
        return (1., -1.)
    a, b, c = amps
    return ((c-b)/(c-a), -1., (b-a)/(c-a))


def estimate(amps, delivered, exposure):
    w = weights(amps)
    def dot(x):
        return sum(a*b for a, b in zip(w, x))
    return divide(-dot(delivered), dot(exposure))


def contrasts():
    rows = read('intervention/rates.csv')
    for key, group in grouped(rows, ('cell', 'pos', 'cycle')):
        if len(group) != 6:
            assert (key == dict(cell='3', pos='3', cycle='4') and len(group) == 1)
            continue
        assert tuple(float(r['A']) for r in group) == AMPS
        assert all(float(r['dev_A']) < .01 and abs(float(r['last_V'])-2.70)<.01
                   for r in group)
        for n in (2, 3):
            for idx in combinations(range(6), n):
                def field(k):
                    return [float(group[i][k]) for i in idx]
                current, j, d = map(field, ('A', 'J', 'D'))
                w = weights(current)
                yield dict(**key, channels=''.join(str(i+1) for i in idx),
                           leverage=sum(x*y for x,y in zip(w,j)),
                           estimate=estimate(current, d, j),
                           meter=estimate(current, field('meter'), j),
                           fixed=estimate(current, d, [3.7*h for h in field('h')]))


def report():
    data = list(contrasts())
    rows = []
    for key, r in grouped(data, ('channels',)):
        y = [v['estimate'] for v in r]
        rows.append(dict(**key, n=len(y), minimum=min(y), median=median(y), maximum=max(y),
                         negative=sum(x < 0 for x in y), fp=sum(x >= 10. for x in y),
                         meter_median=median(v['meter'] for v in r),
                         meter_fp=sum(v['meter'] >= 10. for v in r),
                         fixed_median=median(v['fixed'] for v in r),
                         fixed_fp=sum(v['fixed'] >= 10. for v in r)))
    return {'rate_tests': table(data), 'rate_scores': table(rows)}


if __name__ == '__main__':
    run(report())
