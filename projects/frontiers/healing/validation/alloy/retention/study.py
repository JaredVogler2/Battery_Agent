"""Offline derived results. No network or dependencies."""
import csv
import io
from itertools import product
import json
from pathlib import Path
from statistics import mean, median
from inventory import diagnose

HERE = Path(__file__).resolve().parent


def assay_bounds(w_low, w_high, measured, err_each, nuisance=0):
    """Signed extra sink, preloaded PV minus preloaded PP, four state readings.

    'measured' is the observed contrast of the two changes in residual inventory.
    Nuisance is an absolute bound on the remaining *contrast* error.
    """
    err = 4 * err_each + nuisance
    return w_low - measured - err, w_high - measured + err


def first_gap(return_low, input_high, preload_high, measured, err_each, nuisance):
    """Lower bounds on total withholding reduction and permanent sink reduction.

    measured = residual at low preload minus residual at high preload.
    """
    total_low = return_low - input_high - preload_high
    return total_low, total_low - measured - 2*err_each - nuisance


def trip_tables(rows):
    trips, summaries = [], []
    for group in ('Li_D', 'Li_I', 'Zhang'):
        subset = [r for r in rows if r['group'] == group]
        lines = []
        for r in subset:
            x = diagnose(r)
            # Other treatments in the same workbook, excluding this arm.
            # Zhang has one cell, so this control is inapplicable.
            predicted = (r["Da"] * median(t["Ic"]/t["Dc"] for t in subset if t != r)
                         if group != 'Zhang' else None)
            errors = {k:x[k] for k in (
                'err_I','repeat_D_err_I','repeat_I_err_I','err_D','repeat_D_err_D')}
            if predicted is not None:
                errors['borrow_err_I'] = predicted-r['Ic']
            lines.append(errors)
            trips.append(dict(group=group, arm=r['key'], a=r['a'], c=r['c'],
                              W=r['W'], E=x['E'], net=x['net'], G=x['G'],
                              Wlow=r['Wbox'][0], Whigh=r['Wbox'][1],
                              Elow=r['Ebox'][0], Ehigh=r['Ebox'][1],
                              Glow=r['Gbox'][0], half_t=x['threshold_low'],
                              I_prediction=x['predicted'], I_observed=r['Ic'],
                              I_error_low=r['errorbox'][0], I_error_high=r['errorbox'][1],
                              **{k:v for k,v in errors.items() if k!='borrow_err_I'},
                              borrow_err_I=errors.get('borrow_err_I','')))
        for k in lines[0]:
            target = 'I' if k.endswith('_I') else 'D'
            errors = [abs(p[k]) for p in lines]
            summaries.append(dict(group=group, target=target, method=k, N=len(lines),
                                  MAE=mean(errors), MedAE=median(errors), MaxAE=max(errors),
                                  won_vs_repeatD=sum(e < abs(p['repeat_D_err_'+target])-1e-8
                                                     for p,e in zip(lines,errors))))
    return trips, summaries


def formation_table(y):
    out = []
    u, m = y[:3], y[3:6]
    for k in ('D40','D38','D35','D30','D25','native_D','Whkg25'):
        delta = lambda f: mean(map(f,m))-mean(map(f,u))
        di, dd = delta(lambda r:r['I']), delta(lambda r:r[k])
        diff = [b[k]-a[k] for a,b in product(u,m)]
        x = dict(variable=k, bare=mean(a[k] for a in u),
                 Al=mean(b[k] for b in m), difference=dd,
                 min_pair=min(diff), max_pair=max(diff))
        if k.startswith('D') or k=='native_D':
            gain = [(a['I']-a[k])-(b['I']-b[k]) for a,b in product(u,m)]
            x.update(dI=di, B_reduction=dd-di, min_B_reduction=min(gain),
                     max_B_reduction=max(gain))
        out.append(x)
    return out


def binder_tables(jun):
    series = []
    for s in jun['series']:
        _, pv, _, pp = s['B']
        series.append(dict(cycle=s['cycle'], PVLi_minus_PPLi_B=pv-pp,
                           PVLi_minus_PPLi_D=s['D'][1]-s['D'][3],
                           PVLi_minus_PPLi_I=s['I'][1]-s['I'][3],
                           PV_Li_effect_B=pv-s['B'][0], PP_Li_effect_B=pp-s['B'][2],
                           interaction_B=s['GB'], interaction_I=s['GI'],
                           interaction_D=s['GD']))
    start, end = next(y for y in jun['series'] if y['cycle']==10), jun['series'][-1]
    W = [e-a for a,e in zip(start['B'],end['B'])]
    fade = [a-e for a,e in zip(start['D'],end['D'])]
    out, gates = [], []
    for j, r in enumerate(jun['arms']):
        out.append(dict(key=r['key'], upper=r['high_V'], P=r['P'], I1=r['I1'], D1=r['D1'],
                        P_plus_B1=r['P']+r['B1'], P_plus_B100=r['P']+r['B100'],
                        peak_if_no_sink=r['peak_demand'], D10=start['D'][j],
                        D100=end['D'][j], W=W[j], fade=fade[j], G=fade[j]-W[j],
                        Gmin001=r['boxes']['0.01']['G'][0], Gmin005=r['boxes']['0.05']['G'][0],
                        sink_low_path=0, sink_high_path=r['W_hi_sink_path']))
        assert r['min_L100'] == 0
    for ce in jun['arms'][0]['boxes']:
        boxes = [r['boxes'][ce]['W'] for r in jun['arms']]
        low, high = boxes[1][0]-boxes[3][1], boxes[1][1]-boxes[3][0]
        # Allow additional independent +/-2% mass normalization in each arm.
        mass_low = min(x*y for x,y in product(boxes[1],(.98,1.02))) - max(
                        x*y for x,y in product(boxes[3],(.98,1.02)))
        mass_high = max(x*y for x,y in product(boxes[1],(.98,1.02))) - min(
                         x*y for x,y in product(boxes[3],(.98,1.02)))
        # At a measured zero residual contrast, sufficient per-reading tolerances.
        gates.append(dict(CE_pp=float(ce), pre_T=W[1]-W[3], pre_T_low=low, pre_T_high=high,
                          all_four_low=low-boxes[0][1]+boxes[2][0],
                          all_four_high=high-boxes[0][0]+boxes[2][1],
                          pre_T_low_mass2=mass_low, pre_T_high_mass2=mass_high, sign_tol=low/4, majority_tol=low/8,
                          sign_tol_mass2=mass_low/4, majority_tol_mass2=mass_low/8))
    return series, out, gates


def table(rows):
    buf = io.StringIO()
    c = csv.DictWriter(buf, fieldnames=rows[0].keys(), lineterminator='\n')
    c.writeheader()
    for row in rows:
        c.writerow({k:round(v,6) if type(v) is float else v for k,v in row.items()})
    return buf.getvalue()


def results():
    w = json.loads((HERE / "statistics.json").read_text())
    trips, errors = trip_tables(w['excursions'])
    binder, arms, gates = binder_tables(w['jun'])
    data = {'excursions':trips, 'errors':errors, 'binder':binder, 'arms':arms, 'assay':gates,
            'formation':formation_table(w['formation']['first'])}
    return {name+'.csv':table(rows) for name,rows in data.items()}


if __name__ == '__main__':
    for filename, data in results().items():
        (HERE / filename).write_text(data)
        print(filename, len(data.splitlines())-1)
