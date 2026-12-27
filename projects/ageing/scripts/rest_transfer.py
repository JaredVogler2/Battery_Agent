"""A30. Held-file transfer between records with the same model and chamber."""
from collections import defaultdict
from decimal import Decimal
from itertools import product
from statistics import mean
import sys

from cycling_energy import artifact
from rest_bounds import series

MV = 10**12
READINGS = {'early':(10,), 'last':('end',), 'paired':(10,'end')}


def point(row, method):
    # Convert decimal readings to exact integer units so midpoint ties are retained.
    values = [Decimal(row[f'V_{s}'])*1000*MV for s in READINGS[method]]
    if any(v!=int(v) for v in values):
        raise ValueError('increase precision')
    return tuple(map(int,values))


def nearest(knots, x):
    best, values = None, []
    for v,y in knots:
        dist = max(abs(a-b) for a,b in zip(x,v,strict=True))
        if best is None or dist<best:
            best, values = dist, [y]
        elif best==dist:
            values.append(y)
    return mean(values)


def neighbors(donors, x):
    return mean(nearest(d,x) for d in donors)


def scalar_extrema(donors, centre, radius):
    """Sharp range over a closed interval for scalar nearest-neighbor forecasts.

    Scale by four so both the Voronoi boundaries and open-cell probes are integral.
    Evaluate ties explicitly, including repeated voltages with unequal multiplicities.
    """
    if radius<0:
        raise ValueError('negative radius')
    lo,hi = 4*(centre-radius),4*(centre+radius)
    boundaries = {lo,hi}
    scaled = []
    for d in donors:
        xs = sorted({x for (x,),y in d})
        boundaries.update(2*(x+y) for x,y in zip(xs,xs[1:]) if lo<2*(x+y)<hi)
        scaled.append([((4*x,),y) for (x,),y in d])
    marks = sorted(boundaries)
    probes = marks + [(a+b)//2 for a,b in zip(marks,marks[1:])]
    forecasts = [neighbors(scaled,(q,)) for q in probes]
    return min(forecasts),max(forecasts)


def estimate(target, donors, method):
    if not donors or any(r['cell']==target['cell'] or r['model']!=target['model'] or
                         r['chamber']!=target['chamber'] for donor in donors for r in donor):
        raise ValueError('invalid donor')
    if method=='mean':
        return mean(mean(float(r['actual']) for r in d) for d in donors), {}
    if method=='index':
        # If a donor ended before the requested pulse, its remaining energy is zero.
        return mean(next((float(r['actual']) for r in d if r['pulse']==target['pulse']),0.)
                    for d in donors), {}
    labels = [[(point(r,method),float(r['actual'])) for r in d] for d in donors]
    x = point(target,method)
    nominal = neighbors(labels,x)
    ranges = {}
    for mv in (1,5):
        step = mv*MV
        options = [neighbors(labels,tuple(a+b for a,b in zip(x,delta)))
                   for delta in product((-step,0,step), repeat=len(x))]
        ranges[f'min_{mv}'] = min(options)
        ranges[f'max_{mv}'] = max(options)
        if len(x)==1:
            a,b = scalar_extrema(labels,x[0],step)
            ranges[f'min_interval_{mv}'] = a
            ranges[f'max_interval_{mv}'] = b
    return nominal, ranges


def predict(groups, clean):
    for (model,t,cell), rows in sorted(groups.items()):
        if clean and (model!='HAIDI' or rows[0]['repaired']=='True'):
            continue
        donors = [seq for (m,temp,c),seq in groups.items() if (m,temp)==(model,t)
                  and c!=cell and not (clean and seq[0]['repaired']=='True')]
        if len(donors)!=(2 if clean and t==45 else 3):
            raise ValueError('unexpected donor count')
        for r in rows:
            inputs = {k:v for k,v in r.items() if k not in ('actual','time_h')}
            values = {}
            for method in ('mean','index',*READINGS):
                val, span = estimate(inputs,donors,method)
                values[method] = val
                values.update({method+'_'+k:y for k,y in span.items()})
            yield dict(model=model,sample='clean' if clean else 'all',chamber=t,cell=cell,
                       pulse=int(r['pulse']),donors='|'.join(d[0]['cell'] for d in donors),
                       actual=float(r['actual']),**values)


def summary(rows):
    groups = defaultdict(list)
    for r in rows:
        for t in ('all',r['chamber']):
            groups[r['model'],r['sample'],t].append(r)
    for (model,sample,t),group in groups.items():
        for mv in (0,1,5,'interval_1','interval_5'):
            scores = {}
            methods = READINGS if mv else ('mean','index',*READINGS)
            if isinstance(mv,str):
                methods = ('early','last')
            for method in methods:
                errors = defaultdict(list)
                for r in group:
                    if mv:
                        endpoints = [r[f'{method}_{side}_{mv}'] for side in ('min','max')]
                        val = max(endpoints, key=lambda v:abs(v-r['actual']))
                    else:
                        val = r[method]
                    errors[r['chamber'],r['cell']].append(val-r['actual'])
                scores[method] = {k:mean(map(abs,v)) for k,v in errors.items()}
            for method, losses in scores.items():
                worst = max(group,key=lambda r:max(abs(r[f'{method}_{z}_{mv}']-r['actual'])
                            for z in ('min','max')) if mv else abs(r[method]-r['actual']))
                def high(r):
                    return r[f'{method}_max_{mv}'] if mv else r[method]
                def low(r):
                    return r[f'{method}_min_{mv}'] if mv else r[method]
                mae = mean(losses.values())
                base = mean(scores['last'].values())
                wins = sum(v<scores['last'][k]-1e-10 for k,v in losses.items())
                over = max(0,max(high(r)-r['actual'] for r in group))
                bias = defaultdict(list)
                for r in group:
                    bias[r['chamber'],r['cell']].append(r[method]-r['actual'])
                yield dict(model=model,sample=sample,chamber=t,
                           domain='interval' if isinstance(mv,str) else ('grid' if mv else 'nominal'),
                           mV=str(mv).split('_')[-1],method=method,
                           records=len(group),files=len(losses),mae_Wh=mae,
                           same_index='' if mv else sum(abs(r[method]-r['index'])<1e-9 for r in group),
                           same_last='' if mv else sum(abs(r[method]-r['last'])<1e-9 for r in group),
                           bias_Wh='' if mv else mean(mean(u) for u in bias.values()),
                           gain_pct=100*(1-mae/base),wins=wins,
                           max_over_Wh=over,max_abs_Wh=max(high(worst)-worst['actual'],
                                                          worst['actual']-low(worst)),
                           above_025=sum(high(r)-r['actual']>.25 for r in group),
                           worst=f"{worst['cell']}_{worst['chamber']}_{worst['pulse']}",
                           average_pass=mae<=.8*base and wins>len(losses)/2,over_pass=over<=.25)


def run(write=False):
    groups = series()
    rows = [r for flag in (False, True) for r in predict(groups,flag)]
    artifact('predictions',rows,write,'rest_transfer')
    artifact('summary',list(summary(rows)),write,'rest_transfer')
    print('Checked',len(rows),'matched target rows including the repaired-file sensitivity.')


if __name__=='__main__':
    run('--write' in sys.argv)
