"""Show dispersion and the influence of each cell without changing the gate."""
from collections import defaultdict
from statistics import mean
import csv
from compare import OUT, match, write

if __name__ == '__main__':
    with (OUT/'cold_cycles.csv').open() as f:
        rows = [r for r in csv.DictReader(f) if r['model']=='Na_HE']
    cp = defaultdict(list)
    report = []
    for r in rows:
        if r['mode']=='CP' and r['repeat']=='2':
            cp[r['cell']].append(tuple(float(r[k]) for k in ('discharge_h','input_Wh','output_Wh')))
        if r['mode']=='CP' and float(r['rate'])>=.33:
            report.append(dict(cell=r['cell'],rate=r['rate'],repeat=r['repeat'],
                               efficiency=float(r['output_Wh'])/float(r['input_Wh']),
                               imbalance_Ah=float(r['input_Ah'])-float(r['output_Ah']),
                               peak_C=float(r['peak_C'])))
    write('cold_audit.csv',report)
    with (OUT/'boundary.csv').open() as f:
        pairs = [r for r in csv.DictReader(f) if r['temp_C']=='10' and r['model']=='Na_HE']
    estimates = []
    for omit in ['none', *sorted(cp)]:
        kept = [r for r in pairs if r['cell']!=omit]
        result = dict(excluded=omit, gain_pp=mean(float(r['gain_pp']) for r in kept))
        for h in (2,4):
            values = [match(points,h) for key,points in cp.items() if key!=omit]
            result[f'eff_{h}h']=mean(o/i for i,o in values)
        estimates.append(result)
    write('influence.csv', estimates)
