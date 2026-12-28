"""Independent replay using A32 forecasts, plus ablations and missingness stress."""
import csv
from collections import defaultdict
from decimal import Decimal as D
from pathlib import Path
from statistics import mean
import sys
import cycling_energy
from voltage import table

ROOT = Path(__file__).resolve().parent
cycling_energy.ROOT = ROOT


def run(write=False):
    inputs = {r['record']:r for r in table('a123_inputs') if r['pulse']=='1'}
    files = defaultdict(list)
    for r in table('a123_predictions'):
        if r['scenario'] in ('latest','inclusive','meter'):
            files[r['scenario'],r['outcome'],r['cell']].append(r)
    with (ROOT/'a123_drift_visits.csv').open() as f:
        control = {r['record']:r for r in csv.DictReader(f)}
    groups = defaultdict(list)
    seen = set()
    for (scenario,outcome,cell),rows in files.items():
        prior = {r['record']:r['prior'] for r in rows}
        for r in rows:
            older = prior.get(r['prior'])
            if not older:
                continue
            recent = inputs[r['prior']]
            a = inputs[older]
            n1,n2,n3 = map(int,(a['cycle'],recent['cycle'],r['cycle']))
            assert n1<n2<n3 and a['cell']==recent['cell']==cell
            change = (D(recent[outcome])-D(a[outcome]))*(n3-n2)/(n2-n1)
            if scenario=='latest' and outcome=='actual':
                seen.add(r['record'])
                assert abs(change+D(control[r['record']]['shift_Wh']))<D('1e-8')
            for method in ('early','last','index'):
                for adjusted in (False,True):
                    val = D(r[method]) + (change if adjusted else D(0))
                    groups[scenario,outcome,method,adjusted].append(dict(cell=cell,
                            record=r['record'],pulse=r['pulse'],estimate_Wh=float(val),
                            error_Wh=float(val-D(r['truth']))))
    assert set(control)==seen
    scores = []
    for (scenario,outcome,method,adjusted),obs in groups.items():
        cells = defaultdict(lambda:defaultdict(list))
        for r in obs:
            cells[r['cell']][r['record']].append(r['error_Wh'])
        es = [r['error_Wh'] for r in obs]
        def score(fn):
            return mean(mean(mean(map(fn,vs)) for vs in files.values()) for files in cells.values())
        if (scenario,outcome,method,adjusted)==('latest','actual','early',True):
            for c in cells.values():
                for record,vs in c.items():
                    assert abs(mean(map(abs,vs))-float(control[record]['shifted_Wh']))<=1.e-9
        worst = max(obs,key=lambda r:abs(r['error_Wh']))
        scores.append(dict(scenario=scenario,outcome=outcome,method=method,adjusted=adjusted,
                           visits=sum(map(len,cells.values())),n=len(es),mae=score(abs),
                           bias=score(float),lo=min(es),hi=max(es),below=sum(x<-.25 for x in es),
                           above=sum(x>.25 for x in es),negative=sum(x['estimate_Wh']<0 for x in obs),
                           worst=worst['record']+'_'+worst['pulse']))
    cycling_energy.artifact('stress',scores,write,'a123')
    print('Reconstructed shifts from A32 and checked',len(scores),'cases.')


if __name__=='__main__':
    run('--write' in sys.argv)
