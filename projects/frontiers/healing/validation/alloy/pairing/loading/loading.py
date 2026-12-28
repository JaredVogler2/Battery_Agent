"""Areal mass and energy limits for high-voltage all-solid-state controls."""
import csv
import io
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
try:
    from materials import exact_pair
    from limits import truncate
finally:
    sys.path.pop(0)

# Pouch film masses in mg, areas in cm². No mass inferred from a photograph.
AP, AN, AS = 5*5.5, 5.2*5.7, 5.5*6
POS, NEG, SEPS = 924., 300., AS*2*100/10000  # last in cm³, before CIP
P = POS*.99*.60
K = 96485.33212/(3.6*6.94)
FDRY = 1.5/1.762
H, TARGET = .10, 300.
RATE = {'E1':.1,'F1':.1,'F2':.2,'F3':.333,'F5':.5}
AREA = 10.2*5.2/50


def foils(negative_ratio):
    return 15*2.6989/20 + 23/44*6*8.96*negative_ratio/10


def support(geometry, sheet=3.28):
    """Mass mg per cm² of positive, excluding positive and package."""
    if geometry=='Ying':
        return NEG/AP + foils(AN/AP) + AS/AP*sheet
    if geometry=='Wang':
        return foils(AREA)+AREA*(2.3/.999+4000/K+sheet)
    raise ValueError('unknown geometry')


def budget(e, p, rest, f, target=TARGET, hardware=H):
    """All areal values, with e in mWh/cm² and mass in mg/cm²."""
    if not (0<f<=1 and e>0 and p>0 and rest>=0 and 0<=hardware<1 and target>0):
        raise ValueError('invalid mass budget')
    stack = p/f + rest
    required = target*stack/(1000*(1-hardware))
    allowance = 1000*(1-hardware)*e/target - rest
    return {'Wh_kg':1000*(1-hardware)*e/stack,
            'requires_mWh_cm2':required,'margin_mWh_cm2':e-required,
            'positive_allowance_mg_cm2':allowance,
            'min_fraction':p/allowance if allowance>0 else None}


def observed():
    return json.loads((HERE/'observed.json').read_text())


def pouch(data):
    for t,c in RATE.items():
        for b in data[t]['results']:
            e,q = b['E_mWh'], b['Q_mAh']
            lo,hi = b['E_low'],b['E_high']
            room = 1000*e/TARGET - POS - NEG
            room_hi = 1000*hi/TARGET - POS - NEG
            yield dict(trace=t,rate_C=c,stop_V=b['stop_V'],Q_mAh_cm2=q/AP,
                avg_V=e/q,E_mWh_cm2=e/AP,E_low=lo/AP,E_high=hi/AP,
                films_only_Wh_kg=1000*e/(POS+NEG),
                films_only_upper_Wh_kg=1000*hi/(POS+NEG),
                remaining_at_300_mg=room,remaining_upper_mg=room_hi,
                max_mean_sep_g_cm3=room/1000/SEPS,
                max_upper_mean_sep_g_cm3=room_hi/1000/SEPS)


def life(data):
    for label,cap in [*data['S29_mAh'].items(),('max_26_100',data['S29_best_after_25_mAh'])]:
        # +2 mAh covers about seven pixels on the SI capacity scale.
        yield dict(cycle=label,Q_mAh=cap, Q_mAh_cm2=cap/AP,
                   upper_mWh_at_4p4V=4.4*(cap+2),
                   films_upper_Wh_kg=4.4*(cap+2)*1000/(POS+NEG))


def scenarios(src):
    for t in RATE:
        for s in src['Ying'][t]['results']:
            yield (t,'Ying',s['stop_V'],P/AP,.594,s['E_mWh']/AP,s['E_high']/AP)
    for name, r in src['Hu'].items():
        for c in r['match']:
            yield (name,'Wang',c['stop_V'],r['matched_mg_cm2'],.75,
                   c['E_pos_mWh_cm2']-c['E_neg_mWh_cm2'],None)
    for stop in (2.,3.):
        model,x = exact_pair('pre','Al',cutoff=stop)
        first = model.run(x)
        y = truncate(model,x,first,first.charge_mAh)
        yield ('Al','Wang',stop,x,FDRY,y.net_mWh,None)


def project(src):
    for name,geom,v,p,f,e,high in scenarios(src):
        for sheet in (3.28,7.9):
            r=support(geom,sheet)
            def get(frac):
                return budget(e,p,r,frac)['Wh_kg']
            yield dict(trace=name,negative=geom,stop_V=v,
               sheet_mg_cm2=sheet,support_mg_cm2=r,positive_mg_cm2=p,E_mWh_cm2=e,
               baseline_fraction=f,**budget(e,p,r,f),
               min_fraction_at_image_high=budget(high,p,r,f)['min_fraction'] if high else None,
               if_59p4pct_Wh_kg=get(.594),if_72p5pct_Wh_kg=get(.725),
               if_75pct_Wh_kg=get(.75),if_80pct_Wh_kg=get(.8),
               if_dry_Wh_kg=get(FDRY),if_100pct_Wh_kg=get(1.))


def controls(src):
    for name,r in src['Hu'].items():
        p = r['matched_mg_cm2']
        upper_E = r['return_mAh_g']*r['mean_V_vs_Li']*p/1000
        def ideal(w):
            return budget(upper_E,p,support('Wang'),w)
        yield dict(trace=name,source_load_mg_cm2=r['positive_mg_cm2'],
            curve_return_mAh_cm2=r['positive_mg_cm2']*r['return_mAh_g']/1000,
            source_input_mAh_cm2=r['table_input_mAh_cm2'],
            load_at_Wang_input_mg_cm2=p,
            return_at_Wang_input_mAh_cm2=p*r['return_mAh_g']/1000,
            cathode_E_mWh_cm2=upper_E,
            min_fraction_zero_neg=ideal(.75)['min_fraction'],
            max_Wh_kg_zero_neg=ideal(.75)['Wh_kg'],
            shortfall_mWh_cm2=-ideal(.75)['margin_mWh_cm2'])


def design():
    """Additional fractions are stress cases. No inter-material curve swap."""
    for v in (2.,3.):
        model,p=exact_pair('pre','Al',cutoff=v)
        run=model.run(p)
        capped=truncate(model,p,run,run.charge_mAh)
        for w in (.594,.725,.75,.8,FDRY):
            e=capped.net_mWh
            b=budget(e,p,support('Wang'),w)
            avail=(1000*(1-H)*e/TARGET-p/w-support('Wang',0))/AREA
            allowed=1-.01-.99*.03-b['min_fraction']
            yield dict(stop_V=v,active_fraction=w,matched_mg_cm2=p,
                max_Q_mAh_cm2=capped.return_mAh,model_E_mWh_cm2=e,
                required_E_mWh_cm2=b['requires_mWh_cm2'],
                nominal_loss_allowance_fraction=b['margin_mWh_cm2']/e,
                Wh_kg=b['Wh_kg'],max_sheet_mg_cm2=avail,
                max_LIC_fraction_at_3p28=allowed,
                max_LIC_per_oxide_at_3p28=allowed/b['min_fraction'],
                required_cut_vs_Ying=1-(allowed/b['min_fraction'])/(37/60))


def survival(src):
    candidates=[r for r in design() if r['active_fraction']==FDRY]
    start,finish=candidates
    nominal=finish['model_E_mWh_cm2']/start['model_E_mWh_cm2']
    need=finish['required_E_mWh_cm2']/start['model_E_mWh_cm2']
    for t in RATE:
        low,high=src['Ying'][t]['results'][1:]
        keep=high['E_mWh']/low['E_mWh']
        yield dict(trace=t,rate_C=RATE[t],ratio_E3_over_E2=keep,
            ratio_lower=high['E_low']/low['E_high'],
            ratio_upper=high['E_high']/low['E_low'],
            Al_ideal_ratio=nominal, Al_dry_required_ratio=need)


def render(rows):
    stream=io.StringIO()
    w=None
    for row in rows:
        if w is None:
            w=csv.DictWriter(stream,fieldnames=list(row),lineterminator='\n')
            w.writeheader()
        w.writerow({k:format(v,'.7f') if isinstance(v,float) else v for k,v in row.items()})
    return stream.getvalue()


def outputs():
    src=observed()
    return {'pouch.csv':render(pouch(src['Ying'])), 'cycles.csv':render(life(src['Ying'])),
            'budgets.csv':render(project(src)), 'control.csv':render(controls(src)),
            'design.csv':render(design()), 'survival.csv':render(survival(src))}


if __name__=='__main__':
    if sys.argv[1:] not in ([],['--write']):
        raise SystemExit('usage: loading.py [--write]')
    for file,text in outputs().items():
        if sys.argv[1:]:
            (HERE/file).write_text(text)
        elif (HERE/file).read_text()!=text:
            raise SystemExit('update '+file)
        print(file,len(text.splitlines())-1,'rows')
