"""Save the evidence at the target temperature next to every curve estimate.

Run with NumPy. Retain all 211 reported composition groups including failed fits.
Full-archive rank comparisons use the 210 rows common to all three schemes.
"""
import argparse
import csv
from itertools import combinations

import priority
from audit import HERE, SOURCE, encode, require


def compare(records, tables, fits):
    with (SOURCE/'results/recipes.csv').open() as f:
        band = {r['recipe'] for r in csv.DictReader(f)}
    for j in records:
        rid = records[j][0]
        for i in range(3):
            series = tables[i][j]
            temps = [key for key in series if series[key]]
            raw = records[j][2][-20]
            target = series[-20]
            fit = fits[i][j]
            k = 1000*10**priority.predict(fit, -20)
            yield dict(id=j, recipe=rid, in_mass_band=int(rid in band), scheme=f'D{i+1}',
                       fit_pass=int(fit[2] <= -2.5), n_raw=len(raw),
                       n_nonpositive=sum(v<=0 for v in raw), n_raw_low=sum(v<.00125 for v in raw),
                       raw_min=f'{1000*min(raw):.10g}', raw_max=f'{1000*max(raw):.10g}',
                       raw_mixed=int(min(raw)<.00125<=max(raw)), n_retained=len(target),
                       n_retained_low=sum(v<.00125 for v in target),
                       retained_mixed=int(bool(target) and min(target)<.00125<=max(target)),
                       Tmin_C=min(temps), Tmax_C=max(temps),
                       extrapolated=int(not min(temps) <= -20 <= max(temps)),
                       outside_raw_range=int(not 1000*min(raw) <= k <= 1000*max(raw)),
                       prediction_mS_cm=f'{k:.12g}', log_error=f'{fit[2]:.12g}')


def reversals(rows):
    index = {(r['recipe'],r['scheme']):r for r in rows if r['recipe']!='Y016'}
    with (SOURCE/'results/backgrounds.csv').open() as f:
        for pair in csv.DictReader(f):
            a, b = pair['recipe_original'], pair['recipe_new']
            changes = []
            for scheme in ('D1','D2','D3'):
                left, right = (index[rid,scheme] for rid in (a,b))
                require(left['fit_pass'] and right['fit_pass'], 'Missing fit')
                changes.append(float(right['prediction_mS_cm'])-float(left['prediction_mS_cm']))
            yield dict(EMC_pct=pair['EMC_wt_pct'], PC_pct=pair['PC_new_wt_pct'],
                       FSI_mol_pct=pair['FSI_mol_pct'], original=a, changed=b,
                       D1_difference=f'{changes[0]:.9f}', D2_difference=f'{changes[1]:.9f}',
                       D3_difference=f'{changes[2]:.9f}', sign_switch=int(min(changes)<0<max(changes)),
                       D3_extrapolated=int(any(index[rid,'D3']['extrapolated'] for rid in (a,b))))


def context(rows):
    paired = {(r['scheme'], r['id']):r for r in rows}
    schemes = ('D1', 'D2', 'D3')
    common = [j for j in range(1,212) if all(paired[s,j]['fit_pass'] for s in schemes)]
    require(len(common) == 210, 'Expected 210 common fits')
    for scope, ids in [('common', common), ('band', [i for i in common if paired['D1',i]['in_mass_band']])]:
        def k(scheme, j):
            return float(paired[scheme,j]['prediction_mS_cm'])

        for s in schemes:
            cases = [paired[s,j] for j in ids]
            flips = sum((k('D1',i)-k('D1',j))*(k(s,i)-k(s,j)) < 0
                        for i,j in combinations(ids, 2))
            require(len({k(s,j) for j in ids}) == len(ids), 'Unexpected tied predictions')
            high_err = sorted(cases, key=lambda r: -float(r['log_error']))[:6]
            yield dict(scope=scope, scheme=s, groups=len(ids), pairs=len(ids)*(len(ids)-1)//2,
                       inversions_vs_D1=flips, no_data=sum(r['n_retained']==0 for r in cases),
                       extrapolated=sum(r['extrapolated'] for r in cases),
                       outside_raw_range=sum(r['outside_raw_range'] for r in cases),
                       raw_mixed=sum(r['raw_mixed'] for r in cases),
                       retained_mixed=sum(r['retained_mixed'] for r in cases),
                       mixed_in_six_largest_errors=sum(r['raw_mixed'] for r in high_err))


def verify(write=False):
    records = priority.rawdata(SOURCE)
    tables = priority.build(records)
    fits = priority.check_figures(SOURCE,records,tables)
    rows = list(compare(records, tables, fits))
    for name, result in [('support',rows),('reversals',reversals(rows)),('context',context(rows))]:
        path = HERE/(name+'.csv')
        raw = encode(result).encode('ascii')
        if write:
            path.write_bytes(raw)
        require(path.read_bytes()==raw, f'Stale {name} table')
        print(f'Checked {path.name}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    verify(parser.parse_args().write)
