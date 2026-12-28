"""Exploratory drift control. Fixed loads are negative controls for change only."""
from statistics import median
from comparison import read, table, run, grouped, truth, score
from voltage import readout


def compare(times, ma):
    """Reference choices use no labels. For retrospective comparison use common support."""
    first = times[0]
    for n in range(5, len(times)):
        if not first or not all(times[n-5:n+1]):
            continue
        window = sorted(times[n-5:n])
        refs = dict(first=first, last=times[n-1], median5=window[2], upper5=window[3])
        yield n+1, {k: readout(h, times[n], ma) for k, h in refs.items()}


def histories(source, column):
    for key, rows in grouped(read(source), ('cell',)):
        cell = int(key['cell'])
        assert [int(r['cycle']) for r in rows] == list(range(1, len(rows)+1))
        yield cell, [float(r[column]) if r[column] else None for r in rows]


def alternating():
    for c, t in histories('intervention/markers.csv', 'hour'):
        group = '811' if c < 53 else 'pilot' if c == 53 else '523'
        for n, estimates in compare(t, 720 if c < 53 else 640):
            kind = 'ordinary' if n % 2 else 'strong' if n >= 20 else 'weak'
            yield dict(group=group, cell=c, cycle=n, kind=kind, truth=truth(n), **estimates)


def fixed():
    for source, column in [('challenge/life.csv', 'H3'), ('intervention/pilot.csv', 'hour')]:
        for c, ts in histories(source, column):
            data = [dict(cycle=n, **estimates) for n, estimates in compare(ts, 720)]
            for method in ('first', 'last', 'median5', 'upper5'):
                x = [r[method] for r in data]
                alarms = [r['cycle'] for r in data if r[method] >= 10.]
                yield dict(signal=column, cell=c, method=method, possible=len(ts)-5,
                           used=len(x), min_change=min(x), median=median(x), maximum=max(x),
                           flagged=len(alarms), first_flag=alarms[0] if alarms else '')


def report():
    x = list(alternating())
    return dict(change=table(x), change_scores=table(list(score(x, ('group', 'kind'), 'first'))),
                fixed=table(list(fixed())))


if __name__ == '__main__':
    run(report())
