"""Matched duration CP comparison across chamber temperatures."""
from compare import OUT, match, write
from collections import defaultdict
from statistics import mean
import csv


def conditions(name):
    cells = defaultdict(list)
    with (OUT/name).open() as file:
        for r in csv.DictReader(file):
            if r['mode']=='CP' and r['repeat']=='2':
                cells[r['model'],r['cell']].append(tuple(float(r[c]) for c in
                    ('discharge_h','input_Wh','output_Wh','charge_h')))
    groups = defaultdict(list)
    for (model,cell), points in cells.items():
        assert len(points)==5
        for h in (2,4):
            charge, output, hours = match(points,h)
            groups[model,h].append((output/charge,output,hours))
    assert len(groups)==6 and all(len(group)==4 for group in groups.values())
    return {k:tuple(map(mean,zip(*v))) for k,v in groups.items()}


if __name__ == '__main__':
    warm = conditions('cycles.csv')
    cold = conditions('cold_cycles.csv')
    rows = []
    for (model,h),(e,w,t) in sorted(warm.items()):
        ce,cw,ct = cold[model,h]
        rows.append(dict(model=model,hours=h,eff_25=e,eff_10=ce,Wh_25=w,Wh_10=cw,
                         charge_h_25=t,charge_h_10=ct,
                         extra_cells_pct=100*(w/cw-1), extra_input_Wh_per_kWh=1000*(1/ce-1/e)))
    write('climate.csv',rows)
