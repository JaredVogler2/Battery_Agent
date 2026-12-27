"""A28 and A29. Worst-case error from finite windows with unknown offsets."""
from collections import defaultdict
from decimal import Decimal as D
from itertools import combinations, groupby
from statistics import median
import sys

from cycling_energy import artifact
from pause_times import COLUMNS, inputs
from voltage import table

# (independent mV, common mV, pulse energy uncertainty in percent, or absent)
WINDOWS = ((1,0,None), (1,0,1), (1,0,.1), (0,0,None), (.1,0,None),
           (5,0,None), (5,0,1), (0,1,None), (.1,.9,None))
SNAPSHOTS = ((1,0), (0,0), (.1,0), (5,0), (.1,.9))


def overlap(delta, independent, common):
    """Can a common difference of offsets absorb all voltage discrepancies?"""
    lo, hi = min(delta), max(delta)
    return max(hi,-lo)<=2*(independent+common) and hi-lo<=4*independent


def pairs(rows, size, times=None):
    """Row j carries the energy of the upcoming pulse. Stop energy history before j."""
    for i,j in combinations(range(size-1,len(rows)),2):
        a,b = rows[i],rows[j]
        if times:
            dv = [D(a[f'V_{t}'])-D(b[f'V_{t}']) for t in times]
        else:
            dv = [D(rows[i-k]['last_V'])-D(rows[j-k]['last_V']) for k in range(size)]
        energy = []
        for k in range(1,size):
            x,y = (D(rows[m-k]['pulse_Wh']) for m in (i,j))
            energy.append((100*abs(x-y),x+y))
        yield dict(first=int(a['pulse']),second=int(b['pulse']),
                   gap=abs(D(a['actual'])-D(b['actual'])),
                   delta=[v*1000 for v in dv], energy=energy)


def certificate(cases, first, independent, common=0, percent=None):
    """largest_pct is the maximum over all compatible pairs, not just the witness."""
    a,b = D(str(independent)),D(str(common))
    p = None if percent is None else D(str(percent))
    def compatible(pair):
        return (pair['first']>=first and overlap(pair['delta'],a,b) and
                (p is None or all(x<=p*y for x,y in pair['energy'])))
    matches = [r for r in cases if compatible(r)]
    if not matches:
        return dict(bound_Wh=0., compatible=0, pulse_i='', pulse_j='', max_gap_mV='',
                    largest_pct='')
    r = max(matches,key=lambda r:r['gap'])
    return dict(bound_Wh=float(r['gap']/2), compatible=len(matches),
                pulse_i=r['first'],pulse_j=r['second'],max_gap_mV=max(map(abs,r['delta'])),
                largest_pct=float(max((x/y for s in matches for x,y in s['energy']),default=0)))


def history():
    files = defaultdict(list)
    for r in table('chemistry_inputs'):
        if r['rate']=='1C' and int(r['pulse'])>=2:
            files[r['model'],int(r['chamber']),r['cell']].append(r)
    if len(files)!=48:
        raise ValueError('missing 1C sequences')
    for (model,t,cell), rows in sorted(files.items()):
        if [int(r['pulse']) for r in rows]!=list(range(2,len(rows)+2)):
            raise ValueError('pulse order')
        single = list(pairs(rows,1))
        for k in range(1,7):
            choices = list(pairs(rows,k))
            for subset,start in [('available',k+1),('matched',7)]:
                for a,b,p in WINDOWS:
                    base = certificate(single,start,a,b)
                    yield dict(model=model, subset=subset, rests=k, mV=a, common_mV=b,
                               energy_pct='unused' if p is None else p, chamber=t, cell=cell,
                               targets=len(rows)+2-start, single_Wh=base['bound_Wh'],
                               **certificate(choices,start,a,b,p))


def series():
    _, expected = inputs()
    files = defaultdict(list)
    for r in table('pause_voltages'):
        key = r['model'],int(r['chamber']),r['cell']
        pulse = int(r['pulse'])
        if pulse!=len(files[key])+3:
            raise ValueError('nonconsecutive window')
        check = expected[key].pop(pulse)
        if abs(float(check['last_V'])-float(r['V_end']))>1e-9:
            raise ValueError('terminal voltage changed')
        files[key].append(dict(r,actual=check['actual']))
    if set(files)!=set(expected) or any(expected.values()):
        raise ValueError('missing observation')
    return files


def snapshots():
    for (model,t,cell),rows in sorted(series().items()):
        single = list(pairs(rows,1,('end',)))
        for times in [(t,) for t in COLUMNS]+[(10,'end')]:
            choices = list(pairs(rows,1,times))
            for a,b in SNAPSHOTS:
                base = certificate(single,3,a,b)
                yield dict(model=model, reading='_'.join(map(str,times)),mV=a, common_mV=b,
                           chamber=t,cell=cell,targets=len(rows),single_Wh=base['bound_Wh'],
                           **certificate(choices,3,a,b))


def summary(records):
    fields = list(records[0])[:list(records[0]).index('chamber')]
    def key(r):
        return tuple(str(r[k]) for k in fields)
    for _, group in groupby(sorted(records,key=key),key=key):
        rows = list(group)
        data = {k:rows[0][k] for k in fields}
        if len(rows)!=24:
            raise ValueError('missing condition')
        for subset in ('all','unrepaired'):
            selected = [r for r in rows if subset=='all' or
                        (r['model'],r['cell'],r['chamber'])!=('HAIDI','MRe013',45)]
            if subset=='unrepaired' and len(selected)==len(rows):
                continue
            worst = max(selected,key=lambda x:x['bound_Wh'])
            vals = [r['bound_Wh'] for r in selected]
            yield dict(**data, files=subset, sequences=len(vals),
                       targets=sum(r['targets'] for r in selected),
                       median_single_Wh=median(r['single_Wh'] for r in selected),
                       single_above_025=sum(r['single_Wh']>.25 for r in selected),
                       median_Wh=median(vals), worst_Wh=max(vals),
                       above_025=sum(v>.25 for v in vals), above_010=sum(v>.1 for v in vals),
                       better=sum(r['bound_Wh']<r['single_Wh'] for r in selected),
                       worse=sum(r['bound_Wh']>r['single_Wh'] for r in selected),
                       chamber=worst['chamber'] if max(vals) else '',
                       cell=worst['cell'] if max(vals) else '',
                       pulse_i=worst['pulse_i'],pulse_j=worst['pulse_j'])


def run(write=False):
    for prefix, observations in [('rest_history',history),('rest_timing',snapshots)]:
        rows = list(observations())
        artifact('cases',rows,write,prefix)
        artifact('summary',list(summary(rows)),write,prefix)
        print('Checked',len(rows),prefix,'bounds.')


if __name__=='__main__':
    run('--write' in sys.argv)
