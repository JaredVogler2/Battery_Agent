"""A21–A22. Decompose rate differences and audit a one-parameter correction."""
from collections import defaultdict
from itertools import combinations
from statistics import mean
import sys

import numpy as np

from cycling_energy import artifact, metrics
from intermittent import CELLS, CHAMBERS, interpolator
from voltage import table

ANCHORS = (10,25,45)
TEST = (20,30,35)


def parts(energy_a,charge_a,energy_b,charge_b):
    """Symmetric decomposition of W_a - W_b in Wh."""
    if min(charge_a,charge_b)<=0:
        raise ValueError('nonpositive remaining charge')
    va,vb = energy_a/charge_a, energy_b/charge_b
    charge = (charge_a-charge_b)*(va+vb)/2
    voltage = (va-vb)*(charge_a+charge_b)/2
    if abs(charge+voltage-(energy_a-energy_b))>1e-10:
        raise ArithmeticError('decomposition closure')
    return charge,voltage


def split():
    files = defaultdict(list)
    for row in table('intermittent_inputs'):
        files[row['cell'],int(row['chamber']),row['rate']].append(row)
    estimates = {r['record']:float(r['stair']) for r in table('intermittent_predictions')
                 if r['rate']=='1C'}
    for cell in CELLS:
        for t in CHAMBERS:
            slow,fast = files[cell,t,'0.1C'],files[cell,t,'1C']
            by_energy, by_charge = (interpolator((float(r['last_V']),float(r[key])) for r in slow)
                                    for key in ('actual','remaining_Ah'))
            for j,r in enumerate(fast):
                v = float(r['last_V'])
                name = f'{cell}_{t}_1C_{j+1}'
                for match in (('full','voltage') if j==0 else ('voltage',)):
                    if match=='full':
                        a,b = float(slow[0]['actual']),float(slow[0]['remaining_Ah'])
                    else:
                        a,b = by_energy(v), by_charge(v)
                        if abs(a-estimates[name])>1e-8:
                            raise ValueError('A19 disagreement')
                    x,y = float(r['actual']),float(r['remaining_Ah'])
                    q,u = parts(a,b,x,y)
                    yield dict(cell=cell,chamber=t,record=name,match=match,last_V=v,
                               interior=0<j<len(fast)-1,stair=a,prior_Ah=b,actual=x,
                               actual_Ah=y,gap_Wh=a-x,charge_Wh=q,voltage_Wh=u)


def summary(rows):
    for t in sorted(CHAMBERS):
        for label in ('full','voltage','interior'):
            keep = [r for r in rows if r['chamber']==t and
                    (r['match']==label or (label=='interior' and r['interior']))]

            def average(key):
                return mean(mean(r[key] for r in keep if r['cell']==c) for c in CELLS)

            gap = average('gap_Wh')
            yield dict(chamber=t,match=label,records=len(keep),cells=len(CELLS),gap_Wh=gap,
                       mean_charge_Wh=average('charge_Wh'),mean_voltage_Wh=average('voltage_Wh'),
                       voltage_share_pct=100*average('voltage_Wh')/gap,
                       positive_gap=sum(r['gap_Wh']>0 for r in keep),
                       negative_charge_term=sum(r['charge_Wh']<0 for r in keep),
                       negative_voltage_term=sum(r['voltage_Wh']<0 for r in keep))


def minimax(rows):
    """Sharp lower bound and matching scalar for positive inputs."""
    if len(rows)<2 or any(r['stair']<=0 for r in rows):
        raise ValueError('need two or more positive estimates')

    def lower(pair):
        a,b = pair
        return abs(a['stair']*b['actual']-b['stair']*a['actual'])/(a['stair']+b['stair'])

    a,b = max(combinations(rows,2),key=lower)
    bound = lower((a,b))
    scale = (a['actual']+b['actual'])/(a['stair']+b['stair'])
    worst = max(abs(scale*r['stair']-r['actual']) for r in rows)
    if abs(worst-bound)>1e-9:
        raise ArithmeticError('minimax certificate')
    return dict(n=len(rows),scale=scale,bound_Wh=bound,first=a['record'],second=b['record'])


def train(rows,held):
    others = [r for r in rows if r['cell']!=held and r['chamber'] in ANCHORS]
    models = {t:minimax([r for r in others if r['chamber']==t]) for t in ANCHORS}
    models['pooled'] = minimax(others)
    return models


def compare(rows):
    fits, predictions = [], []
    for t in (*sorted(CHAMBERS),'pooled'):
        keep = [r for r in rows if t=='pooled' or r['chamber']==t]
        fits.append(dict(held='none',chamber=t,**minimax(keep)))
    for held in CELLS:
        models = train(rows,held)
        fits.extend(dict(held=held,chamber=t,**cert) for t,cert in models.items())
        anchors = [models[t]['scale'] for t in ANCHORS]
        for r in rows:
            if r['cell']==held and r['chamber'] in TEST:
                t = r['chamber']
                s = float(np.interp(t,ANCHORS,anchors))
                a = r['stair']
                estimates = {f'anchor_{temp}':a*models[temp]['scale'] for temp in ANCHORS}
                predictions.append(dict(cell=held,chamber=t,record=r['record'],actual=r['actual'],
                                        stair=a,pooled=a*models['pooled']['scale'],scale=s,
                                        adjusted=s*a,**estimates))
    scores = []
    for label in ('all',*TEST,*CELLS):
        keep = [r for r in predictions if label in ('all',r['chamber'],r['cell'])]
        for method in ('stair','pooled','adjusted','anchor_10','anchor_25','anchor_45'):
            stats = metrics(keep,method)[0]
            top = max(keep,key=lambda r:abs(r[method]-r['actual']))
            scores.append(dict(group=label,method=method,**stats,worst_absolute_record=top['record'],
                               exceeds_010=sum(abs(r[method]-r['actual'])>.10 for r in keep)))
    return fits,predictions,scores


def run(write=False):
    rows = list(split())
    fits,predictions,scores = compare([r for r in rows if r['match']=='voltage'])
    for name, output in [('parts',rows),('decomposition',list(summary(rows))),('bounds',fits),
                         ('predictions',predictions),('scores',scores)]:
        artifact(name,output,write,'rate_error')
    print('Checked',len(fits),'minimax certificates and',len(predictions),'held-cell forecasts.')


if __name__=='__main__':
    run('--write' in sys.argv)
