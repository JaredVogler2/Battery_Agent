"""A26. Sharp worst errors from identical, overlapping or misordered inputs."""
from collections import defaultdict
from decimal import Decimal
from itertools import combinations
from statistics import median
import sys

from cycling_energy import artifact
from voltage import table

MV = (0, .1, 1, 5)
TEMPS = (None, 0, .1)


def differences(rows):
    """High remaining energy first, regardless of pulse index."""
    for r, s in combinations(rows, 2):
        if float(r['actual']) < float(s['actual']):
            r, s = s, r
        yield dict(first=r['pulse'], second=s['pulse'],
                   delta_mV=1000*(Decimal(r['last_V'])-Decimal(s['last_V'])),
                   delta_C=abs(Decimal(r['temp_C'])-Decimal(s['temp_C'])),
                   gap_Wh=float(r['actual'])-float(s['actual']))


def witness(pairs, mv, degrees, monotone):
    """Worst conflicting pair when each input can vary on a closed interval."""
    width = 2*Decimal(str(mv))
    conflict = []
    for pair in pairs:
        if degrees is not None and pair['delta_C'] > 2*Decimal(str(degrees)):
            continue
        dv = pair['delta_mV']
        if (dv if monotone else abs(dv)) <= width:
            conflict.append(pair)
    if not conflict:
        return dict(bound_Wh=0., first='', second='', delta_mV='', delta_C='', gap_Wh=0.)
    best = max(conflict, key=lambda x:x['gap_Wh'])
    return dict(bound_Wh=best['gap_Wh']/2, **best)


def certificates(rows):
    groups = defaultdict(list)
    for r in rows:
        if r['rate']=='1C':
            groups[r['model'],int(r['chamber']),r['cell']].append(r)
    if len(groups) != 48:
        raise ValueError('missing sequences')
    for (model,t,cell), series in sorted(groups.items()):
        if [int(r['pulse']) for r in series] != list(range(1, len(series)+1)):
            raise ValueError('pulse order')
        for subset, retained in [('all',series), ('interior',series[1:-1])]:
            pairs = list(differences(retained))
            for deg in TEMPS:
                for mv in MV:
                    for monotone in (False,True):
                        yield dict(model=model, subset=subset, temperature_C=deg if deg is not None else 'unused',
                                   voltage_mV=mv, monotone=monotone, chamber=t, cell=cell,
                                   records=len(retained), **witness(pairs,mv,deg,monotone))


def summary(cases):
    keys = ['model','subset','temperature_C','voltage_mV','monotone']
    groups = defaultdict(list)
    for r in cases:
        groups[tuple(r[k] for k in keys)].append(r)
    for key, group in groups.items():
        values = [r['bound_Wh'] for r in group]
        top = max(group,key=lambda r:r['bound_Wh'])
        yield dict(zip(keys,key), sequences=len(group),
                   positive=sum(x>0 for x in values), above_025=sum(x>.25 for x in values),
                   median_Wh=median(values), max_Wh=max(values),
                   worst_chamber=top['chamber'] if max(values) else '',
                   worst_cell=top['cell'] if max(values) else '', first=top['first'], second=top['second'])


def run(write=False):
    rows = list(certificates(table('chemistry_inputs')))
    artifact('bounds',rows,write,'plateau')
    artifact('summary',list(summary(rows)),write,'plateau')
    print('Checked', len(rows), 'worst-error bounds for 48 pulse sequences.')


if __name__ == '__main__':
    run('--write' in sys.argv)
