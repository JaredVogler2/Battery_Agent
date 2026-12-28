"""A33. Exploratory two-visit extrapolation on the A32 cohort."""
from collections import defaultdict
from decimal import Decimal as D
from statistics import mean
import sys

from a123 import load, matches, compare
from cycling_energy import artifact
from pathlib import Path
import cycling_energy

cycling_energy.ROOT = Path(__file__).resolve().parent


def prior_trend(older, recent, cycle):
    """No current measurements or pause counts enter the warning."""
    first, second = older[0], recent[0]
    a,b,c = int(first['cycle']),int(second['cycle']),int(cycle)
    if first['cell']!=second['cell'] or not a<b<c:
        raise ValueError('invalid visit order')
    def drop(field):
        return (D(first[field])-D(second[field]))*(c-b)/(b-a)
    lost = drop('delivered_Ah')
    residual = D(recent[-1]['delivered_Ah'])
    return dict(older=first['record'],prior=second['record'],cycles_before=b-a,
                cycles_ahead=c-b,previous_decline=len(recent)<len(older),
                expected_loss_Ah=float(lost),residual_Ah=float(residual),
                warn=lost>0 and lost>=residual,shift_Wh=float(drop('actual')))


def visits_scored(checks, visits):
    past = {}
    for group,test,refs in matches(checks):
        if group!='latest':
            continue
        cell = test['cell']
        recent = visits[refs[0]['record']]
        if cell not in past:
            past[cell] = recent
            continue
        trend = prior_trend(past[cell],recent,test['cycle'])
        current = visits[test['record']]
        rows = list(compare(current,[recent],'actual'))
        base = [r['early']-r['truth'] for r in rows]
        shifted = [e-trend['shift_Wh'] for e in base]
        yield dict(record=test['record'],cell=cell,cycle=test['cycle'],**trend,
                   rests=len(rows),decline=len(current)<len(recent),
                   increased=len(current)>len(recent),base_Wh=mean(map(abs,base)),
                   shifted_Wh=mean(map(abs,shifted)),base_peak_Wh=max(0,max(base)),
                   shifted_peak_Wh=max(0,max(shifted)),
                   base_above=sum(e>.25 for e in base),shifted_above=sum(e>.25 for e in shifted))
        past[cell] = recent


def summary(rows):
    groups = defaultdict(list)
    for r in rows:
        groups['all'].append(r)
        groups[r['cell']].append(r)
    for subset,group in groups.items():
        def balanced(key):
            by_cell = defaultdict(list)
            for r in group:
                by_cell[r['cell']].append(r[key])
            return mean(mean(v) for v in by_cell.values())
        for method in ('never','previous_decline','warn','always'):
            flagged = [r for r in group if method=='always' or r.get(method,False)]
            detected = sum(r['decline'] for r in flagged)
            yield dict(subset=subset,method=method,visits=len(group),rests=sum(r['rests'] for r in group),
                       declines=sum(r['decline'] for r in group),increases=sum(r['increased'] for r in group),
                       alerts=len(flagged),detected=detected,false=len(flagged)-detected,
                       covered_above=sum(r['base_above'] for r in flagged),
                       base_mae_Wh=balanced('base_Wh'),shifted_mae_Wh=balanced('shifted_Wh'),
                       base_peak_Wh=max(r['base_peak_Wh'] for r in group),
                       shifted_peak_Wh=max(r['shifted_peak_Wh'] for r in group),
                       base_above=sum(r['base_above'] for r in group),
                       shifted_above=sum(r['shifted_above'] for r in group))


def run(write=False):
    rows = list(visits_scored(*load()))
    artifact('drift_visits',rows,write,'a123')
    artifact('drift_summary',list(summary(rows)),write,'a123')
    print('Checked',len(rows),'two-visit extrapolations.')


if __name__=='__main__':
    run('--write' in sys.argv)
