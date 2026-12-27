"""A34–A37. Repeated capacity and cross-procedure comparisons."""
from collections import defaultdict
from datetime import datetime
from statistics import mean
import sys

import a123
from cycling_energy import artifact
from voltage import table

METERS = ('counter','integral')
METHODS = ('persistence','prior_Wh','prior_Ah','first_discharge','initial_ratio','additive')


def paired(rows):
    groups,seen = defaultdict(dict),set()
    for r in rows:
        if r['duplicate_of']:
            if r['body_sha256'] not in seen:
                raise ValueError('unknown duplicate')
            continue
        seen.add(r['body_sha256'])
        batch = groups[r['record']]
        if r['arm'] in batch:
            raise ValueError('ambiguous arm')
        batch[r['arm']] = r
    if len(rows)!=241 or len(seen)!=235:
        raise ValueError('inventory')
    last = {}
    for pair in sorted(groups.values(),key=lambda p:p['a']['start']):
        if set(pair)=={'a'}:
            continue
        a,b = pair['a'],pair['b']
        if (a['end']>=b['start'] or a['start']<=last.get(a['cell'],'') or
                any(a[k]!=b[k] for k in ('cell','cycle','cnt'))):
            raise ValueError('pair order or identity')
        last[a['cell']] = b['end']
        yield a,b


def lag(end,start):
    return (datetime.fromisoformat(start)-datetime.fromisoformat(end)).total_seconds()


def inventory():
    checks,tests = a123.load()
    valid = {r['record'] for scenario,r,_ in a123.matches(checks)
             if scenario in ('initial','latest')}
    for a,b in paired(table('a123_capacity_audit')):
        rec = a['record']
        h = checks.get(rec)
        if h and any(a[k]!=h[k] for k in ('cell','cycle')):
            raise ValueError('pulse test identity')
        order = ('missing' if not h else 'pulse_first' if h['end']<a['start'] else
                 'capacity_first' if b['end']<h['start'] else 'overlap')
        yield dict(record=rec,cell=a['cell'],cycle=int(a['cycle']),cnt=int(a['cnt']),
                   start=a['start'],end=b['end'],between_s=lag(a['end'],b['start']),
                   change_start_C=float(b['start_C'])-float(a['start_C']),
                   change_end_C=float(b['end_C'])-float(a['end_C']),
                   clean=not (a['warnings'] or b['warnings']),order=order,
                   time_to_hppc_s=lag(b['end'],h['start']) if h else '',
                   hppc_end=h['end'] if h else '',hppc_ok=rec in valid,
                   meters_ok=bool(h) and all(x['meter_ok']=='True' for x in (a,b,h)),
                   a=a,b=b,hppc=tests[rec][0] if h else None)


def measured(pair,meter):
    def read(arm):
        a = float(pair[arm][meter+'_Ah'])
        w = float(pair[arm][meter+'_Wh'])
        return dict(Ah=a,Wh=w,V=w/a)
    a,b = read('a'),read('b')
    q,w = (mean([a[k],b[k]]) for k in ('Ah','Wh'))
    h = pair['hppc']
    keys = ('actual','delivered_Ah') if meter=='counter' else ('integral_Wh','integral_Ah')
    row = {k:v for k,v in pair.items() if k not in ('a','b','hppc')}
    row.update(meter=meter,Wh=w,Ah=q,V=w/q,hppc_Wh=float(h[keys[0]]) if h else '',
               hppc_Ah=float(h[keys[1]]) if h else '')
    for k in ('Wh','Ah','V'):
        row.update({'a_'+k:a[k],'b_'+k:b[k],'difference_'+k:b[k]-a[k]})
    return row


def histories(data):
    groups = defaultdict(list)
    for r in data:
        groups[r['meter'],r['cell']].append(r)
    for seq in groups.values():
        if any(x['cycle']>=y['cycle'] or x['end']>=y['start'] for x,y in zip(seq,seq[1:])):
            raise ValueError('visit order')
        yield seq


def splits(records):
    by = defaultdict(list)
    for r in records:
        by[r['cell']].append(r)
    yield 'all',by
    for name,seq in by.items():
        yield name,{name:seq}


def balanced(block,fn):
    return mean(mean(fn(r) for r in seq) for seq in block.values())


def repeats(rows):
    for meter in METERS:
        for cohort in ('clean','including_warnings'):
            subset = [r for r in rows if r['meter']==meter and (r['clean'] or cohort!='clean')]
            for name,block in splits(subset):
                group = sum(block.values(),[])
                for key in ('Wh','Ah','V','start_C','end_C'):
                    field = ('change_' if key.endswith('_C') else 'difference_')+key
                    worst = max(group,key=lambda r:abs(r[field]))
                    yield dict(meter=meter,cohort=cohort,cell=name,pairs=len(group),metric=key,
                               signed=balanced(block,lambda r:r[field]),
                               absolute=balanced(block,lambda r:abs(r[field])),
                               positive=sum(r[field]>1e-10 for r in group),
                               above_004=sum(abs(r[field])>.04+1e-10 for r in group) if key=='Wh' else '',
                               low=min(r[field] for r in group),high=max(r[field] for r in group),
                               extreme=worst['record'])


def crossing(rows,key):
    below = [r[key]<.8*rows[0][key]-1e-10 for r in rows]
    first = next((i for i,v in enumerate(below) if v),None)
    confirmed = next((i for i in range(len(rows)-1) if below[i] and below[i+1]),None)
    def at(i,step=0):
        return rows[i+step]['cycle'] if i is not None else ''
    return dict(first_prior=at(first,-1),first=at(first),confirmed_prior=at(confirmed,-1),
                confirmed=at(confirmed),known_at=at(confirmed,1),last=rows[-1]['cycle'],
                censored=confirmed is None)


def life(rows):
    for cohort in ('clean','including_warnings','aligned_counts'):
        take = [r for r in rows if cohort=='including_warnings' or
                (r['clean'] and (cohort=='clean' or r['cnt']==r['cycle']))]
        for seq in histories(take):
            if seq[0]['cycle']!=0:
                raise ValueError('initial visit')
            for arm in ('','a_','b_'):
                for k in ('Wh','Ah'):
                    yield dict(cohort=cohort,meter=seq[0]['meter'],cell=seq[0]['cell'],
                               series=arm+k,pairs=len(seq),**crossing(seq,arm+k))


def changes(rows,pairs):
    for seq in histories([r for r in rows if r['clean']]):
        base = seq[0]
        for prev,now in zip(seq,seq[1:]):
            q,v,w = (now[k] for k in ('Ah','V','Wh'))
            q0,v0,w0 = (base[k] for k in ('Ah','V','Wh'))
            charge = (q-q0)*(v+v0)/2
            voltage = (v-v0)*(q+q0)/2
            if abs(charge+voltage-w+w0)>1e-10:
                raise ValueError('energy identity')
            common = outer = ''
            if now['meter']=='integral':
                pair = pairs[now['record']]
                common = mean(float(pair[k]['common_now_Wh'])-float(pair[k]['common_initial_Wh'])
                              for k in ('a','b'))
                outer = w-w0-common
            gaps = [100*(now[j+'Ah']/base[j+'Ah']-now[j+'Wh']/base[j+'Wh']) for j in ('a_','b_')]
            yield dict(meter=now['meter'],cell=now['cell'],record=now['record'],cycle=now['cycle'],
                       prior=prev['record'],Wh_pct=100*w/w0,Ah_pct=100*q/q0,gap_pp=100*(q/q0-w/w0),
                       repeat_gap_pp=abs(gaps[1]-gaps[0]),delta_Wh=w-w0,charge_Wh=charge,
                       voltage_Wh=voltage,common_Wh=common,outer_Wh=outer,
                       initial_error_Wh=q*v0-w,prior_error_Wh=q*prev['V']-w)


def retention(rows,dates):
    for meter in METERS:
        for name,block in splits([r for r in rows if r['meter']==meter]):
            group = sum(block.values(),[])
            def matches_dates(cell):
                hit = [r['confirmed'] for r in dates if r['cell']==cell and r['meter']==meter
                       and r['cohort']=='clean' and r['series'] in ('Wh','Ah')]
                return len(hit)==2 and hit[0]!='' and hit[0]==hit[1]
            aligned = all(matches_dates(cell) for cell in block)
            worst = max(group,key=lambda r:abs(r['gap_pp']))
            for method in ('initial','prior'):
                k = method+'_error_Wh'
                yield dict(meter=meter,cell=name,method=method,pairs=len(group),
                           mae_Wh=balanced(block,lambda r:abs(r[k])),bias_Wh=balanced(block,lambda r:r[k]),
                           above_025=sum(r[k]>.25 for r in group),max_abs_Wh=max(abs(r[k]) for r in group),
                           worst_pp=worst['gap_pp'],worst=worst['record'],
                           repeat_at_worst_pp=worst['repeat_gap_pp'],
                           above_2pp=sum(abs(r['gap_pp'])>2 for r in group),
                           same_crossing=aligned,proxy_pass=aligned and abs(worst['gap_pp'])<=2)


def forecast(base,prev,now):
    if (len({r['cell'] for r in (base,prev,now)})!=1 or prev['hppc_end']>=now['start']
            or now['order']!='capacity_first' or base['cycle']>prev['cycle']):
        raise ValueError('time or identity leakage')
    prior = prev['hppc_Wh']
    return dict(persistence=prior,prior_Wh=prior*now['Wh']/prev['Wh'],
                prior_Ah=prior*now['Ah']/prev['Ah'],first_discharge=prior*now['a_Wh']/prev['a_Wh'],
                initial_ratio=base['hppc_Wh']*now['Wh']/base['Wh'],
                additive=prior+(now['Wh']-prev['Wh']))


def predictions(rows):
    for cohort in ('clean','aligned_counts','meter','meter_rebased','including_warnings'):
        usable = [r for r in rows if r['order']=='capacity_first' and r['hppc_ok'] and
                  (cohort=='including_warnings' or r['clean']) and
                  (cohort!='aligned_counts' or r['cnt']==r['cycle']) and
                  (not cohort.startswith('meter') or r['meters_ok'])]
        for seq in histories(usable):
            base = seq[0]
            if base['cycle']!=0 and cohort!='meter_rebased':
                continue
            for prev,now in zip(seq,seq[1:]):
                yield dict(cohort=cohort,meter=base['meter'],cell=base['cell'],cycle=now['cycle'],
                           record=now['record'],prior=prev['record'],baseline=base['record'],
                           truth=now['hppc_Wh'],**forecast(base,prev,now))


def score(rows):
    groups = defaultdict(list)
    for r in rows:
        groups[r['meter'],r['cohort']].append(r)
    for (meter,cohort),data in groups.items():
        for name,block in splits(data):
            group = sum(block.values(),[])
            def losses(method):
                return {c:mean(abs(r[method]-r['truth']) for r in seq) for c,seq in block.items()}
            control = losses('persistence')
            for key in METHODS:
                loss = losses(key)
                errors = [r[key]-r['truth'] for r in group]
                mae = mean(loss.values())
                wins = sum(v<control[k]-1e-10 for k,v in loss.items())
                worst = max(group,key=lambda r:abs(r[key]-r['truth']))
                yield dict(meter=meter,cohort=cohort,cell=name,method=key,visits=len(group),
                           cells=len(loss),mae_Wh=mae,bias_Wh=balanced(block,lambda r:r[key]-r['truth']),
                           gain_pct=100*(1-mae/mean(control.values())),wins=wins,
                           max_abs_Wh=max(map(abs,errors)),max_over_Wh=max(0,max(errors)),
                           above_025=sum(x>.25 for x in errors),below_025=sum(x<-.25 for x in errors),
                           worst=worst['record'],passes=(len(group)>=30 and len(loss)==3 and
                           mae<=.8*mean(control.values()) and wins>=2 and max(errors)<=.25)
                           if name=='all' and key=='prior_Wh' else '')


def run(write=False):
    pairs = {r['record']:r for r in inventory()}
    rows = [measured(p,m) for m in METERS for p in pairs.values()]
    dates = list(life(rows))
    change = list(changes(rows,pairs))
    pred = list(predictions(rows))
    for n,data in [('pairs',rows),('repeats',repeats(rows)),('life',dates),('changes',change),
                   ('retention',retention(change,dates)),('predictions',pred),('summary',score(pred))]:
        artifact(n,list(data),write,'a123_capacity')
    print('Checked',len(pairs),'pairs,',sum(r['order']=='pulse_first' for r in pairs.values()),
          'pulse-first visits,',len(pred),'forecasts including sensitivities.')


if __name__=='__main__':
    run('--write' in sys.argv)
