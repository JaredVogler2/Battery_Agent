"""Interpolate in measured duration, then average individual cell estimates."""
from collections import defaultdict
import csv
from statistics import mean
from pathlib import Path

OUT = Path('results')


def match(points, duration):
    points = sorted(points)
    for (t, *a), (u, *b) in zip(points, points[1:]):
        if t <= duration <= u:
            f = (duration-t)/(u-t)
            return [x+(y-x)*f for x,y in zip(a,b)]
    raise ValueError(f'duration outside measurements: {duration}')


def write(name, rows):
    with (OUT/name).open('w', newline='') as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        for row in rows:
            writer.writerow({k: round(v, 7) if isinstance(v,float) else v for k,v in row.items()})


def crossover(reference, candidate, cycles, price, relative_life, cost=100):
    # Equal cost per delivered kWh at cell terminals.
    ref_capex = cost/(cycles*reference['usable'])
    energy_delta = price*(1/candidate['efficiency']-1/reference['efficiency'])
    return (ref_capex-energy_delta)*cycles*relative_life*candidate['usable']


def main():
    cells = defaultdict(list)
    with (OUT/'cycles.csv').open() as file:
        for row in csv.DictReader(file):
            k = row['model'], row['mode'], int(row['repeat']), row['cell']
            cells[k].append(tuple(float(row[c]) for c in
                ('discharge_h','input_Wh','output_Wh','nominal_Wh','charge_h')))
    assert len(cells) == 48 and all(len(p)==5 for p in cells.values())
    groups = defaultdict(list)
    for (model, mode, repeat, cell), points in sorted(cells.items()):
        for h in (2, 4, 8):
            inp, out, nominal, charge = match(points, h)
            groups[model,mode,repeat,h].append((out/inp, out/nominal, out, charge))
    summary = []
    for (model,mode,repeat,h), values in groups.items():
        assert len(values) == 4
        eff, usable, wh, charge = zip(*values)
        summary.append(dict(model=model, mode=mode, repeat=repeat, hours=h,
                            efficiency=mean(eff), min_eff=min(eff), max_eff=max(eff),
                            usable=mean(usable), output_Wh=mean(wh), charge_h=mean(charge),
                            cells_per_kWh=1000/mean(wh)))
    write('matched.csv',summary)
    cases = []
    for h in (2,4,8):
        data = {r['model']:r for r in summary if r['mode']=='CP' and r['repeat']==2 and r['hours']==h}
        for model in ('Na_HE','Na_HP'):
            for price in (0, .05, .15):
                for cycles in (1000,3000,5000):
                    for life in (.5, .75, 1, 1.25):
                        limit = crossover(data['LFP'],data[model],cycles,price,life)
                        cases.append(dict(model=model,hours=h,price_per_kWh=price,
                                          LFP_effective_cycles=cycles,relative_life=life,
                                          break_even_per_nominal_kWh=limit))
    write('thresholds.csv',cases)


if __name__ == '__main__':
    main()
