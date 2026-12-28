"""Secondary audit of sensitivity and label order for F16."""
from collections import Counter
from statistics import mean,median
import argparse
import csv
import validation as v


def band(r,gain,voltage,ohms,clock=False):
    """Independent leg-gain errors. No timestamps used in the nominal comparison."""
    a=r['charge_mAh']
    b=a-r['net_mAh']
    da=r['charge_box_mAh'] if clock else 0.
    db=r['load_box_mAh'] if clock else 0.
    if min(a-da,b-db)<=0:
        raise ValueError('nonpositive leg')
    j=r['volt_hours']
    dj=r['active_h']*voltage+(r['exposure_box_Vh'] if clock else 0.)
    if j<=dj:
        raise ValueError('nonpositive exposure')
    true=r['truth']
    truth=true/(1+ohms),true/(1-ohms)
    lost=[]
    conductance=[]
    for s in (-1,1):
        x,y=(a+s*da)*(1+s*gain),(b-s*db)*(1-s*gain)
        lost.append(100*(1-y/x))
        conductance.extend((x-y)/(j+q*dj) for q in (-1,1))
    return tuple(lost),truth,(min(conductance),max(conductance))


def best_layer(rows,t):
    """Fewest unavoidable ordering errors at target t over uncertain measurements."""
    events=Counter()
    misses=0
    for (lo,hi),(a,b),_ in rows:
        if t<a:                       # must predict high, adversary can choose hi
            events[hi]+=1
        if t>b:                       # must predict low, adversary can choose lo
            misses+=1
            events[lo]-=1
    best=misses                       # initially predict high for every row
    for x in sorted(events):
        misses+=events[x]
        best=min(misses,best)
    return best


def extremes(boxes):
    ys=sorted(set(y for _,bounds,_ in boxes for y in bounds))
    lower=sum((b-a)*best_layer(boxes,(a+b)/2) for a,b in zip(ys,ys[1:]))/len(boxes)
    upper=mean(max(abs(x-u),abs(y-l)) for _,(x,y),(l,u) in boxes)
    return lower,upper


def layers(records):
    for group in ['CC811_fit','CC811','CC523']:
        rows=[r for r in v.sample(group,records) if r['end_ok'] and r['dose']=='strong']
        for gain,dv,res,clock in [(0,0,0,False),(.0001,.003,0,False),
                                   (.0005,.003,0,False),(.001,.003,0,False),
                                   (.001,.003,.05,False),(.001,.003,0,True)]:
            lo,hi=extremes([band(r,gain,dv,res,clock) for r in rows])
            if gain==0 and abs(v.oracle(rows)-lo)>1.e-8:
                raise ValueError('isotonic cross-check')
            yield dict(group=group,q_error_pct=100*gain,v_error_mV=dv*1000,
                       resistor_pct=100*res,interpolation=clock,
                       monotone_lower=lo,meter_upper=hi,advantage_floor=lo-hi)


def clocks():
    info={}
    for prefix in ('','random_'):
        with (v.HERE/(prefix+'clocks.csv')).open() as f:
            for r in csv.DictReader(f):
                key=tuple(int(r[k]) for k in ('cell','slot','shunt'))
                info[key]={k:float(x) for k,x in r.items() if k not in ('group','cell','slot','shunt')}
    return info


def unguarded(rows):
    """Ablation only, removing the planned voltage endpoints."""
    for r in rows:
        if r['end_ok'] is not None:
            yield dict(r,end_ok=1,common=int(r['slot']<1000 and all(m in r for m in v.METHODS)))


def calibration(rows,cut):
    """Retrospective dependence on reference. Other normals are future data."""
    for cell in sorted(set(r['cell'] for r in rows)):
        negatives=[r for r in rows if r['cell']==cell and not r['shunt'] and r['status']=='ok']
        if not negatives:
            continue
        eligible=[r for r in negatives if r['common']]
        if len(eligible)<2:
            continue
        ref=next(r for r in negatives if r['slot']==1000)
        def score(r,base):
            return r['loss']+12.5*(r['tau_s']/base['tau_s']-1)
        counts=[sum(score(r,base)>cut for r in eligible if base is not r) for base in eligible]
        yield dict(cell=cell,group=ref['group'],initial_s=ref['tau_s'],
                   median_later_s=median(r['tau_s'] for r in eligible),ordinary_n=len(eligible),
                   alarms_initial=sum(score(r,ref)>cut for r in eligible),
                   alternative_n=len(eligible)-1,alerts_min=min(counts),alerts_max=max(counts))


def contrasts(rows):
    for cell in sorted(set(r['cell'] for r in rows)):
        block={(r['slot'],r['shunt']):r for r in rows if r['cell']==cell and r['slot'] in (10,20,30)
               and r['end_ok'] is not None}
        if len(block)!=6:
            continue
        parts=[]
        for label in [0,1]:
            weights=(1,-2,1)
            triplet=[block[i,label] for i in (10,20,30)]
            nominal=sum(w*r['balance'] for w,r in zip(weights,triplet))
            sides=[]
            for uncertainty in [False,True]:
                box=[band(r,.001,.003,.05,uncertainty)[-1] for r in triplet]
                sides.append([sum(w*b[int(w*s>0)] for w,b in zip(weights,box)) for s in [-1,1]])
            parts.append((nominal,*sides))
        a,b=parts
        yield dict(group=block[10,0]['group'],cell=cell,
                   all_closed=int(all(r['end_ok'] for r in block.values())),
                   ordinary=a[0],shunt=b[0],contrast=b[0]-a[0],
                   lower=b[1][0]-a[1][1],upper=b[1][1]-a[1][0],
                   lower_interpolation=b[2][0]-a[2][1],upper_interpolation=b[2][1]-a[2][0])


def omitted(rows,cuts):
    for group in ['CC811','CC523']:
        allrows=v.sample(group,rows)
        for cell in sorted(set(r['cell'] for r in allrows)):
            rr=[r for r in allrows if r['cell']!=cell]
            strong=[r for r in rr if r['end_ok'] and r['dose']=='strong']
            out=dict(group=group,omitted=cell,mae=mean(abs(r['balance']-r['truth']) for r in strong),
                     oracle=v.oracle(strong))
            for k in ('combined','loss','loss_delta'):
                s=v.screening(rr,k,cuts[k])
                out[k+'_strong']=s['strong_alerts']
                out[k+'_ordinary']=s['normal_alerts']
            yield out


def exposure(records):
    """Secondary comparator. Fit one effective voltage on the development positives."""
    train=[r for r in v.sample('CC811_fit',records) if r['dose']=='strong' and r['end_ok']]
    # Absolute error |I/V - G| is |I| times absolute error in 1/V.
    weights=sorted((r['truth']*r['active_h']/r['net_mAh'],
                    abs(r['net_mAh']/r['active_h'])) for r in train if r['net_mAh'])
    total=sum(w for h,w in weights)
    cum=0.
    for h,w in weights:
        cum+=w
        if cum>=total/2:
            break
    if h<=0:
        raise ValueError('nonpositive voltage')
    for g in ['CC811_fit','CC811','CC523']:
        block=[r for r in v.sample(g,records) if r['dose']=='strong' and r['end_ok']]
        d=dict(group=g,n=len(block),effective_V=1/h)
        for name in ('loss','net_mAh','time','balance'):
            d[name+'_oracle']=v.oracle([dict(r,loss=r[name]) for r in block])
        d['fixed_training_mae']=mean(abs(h*r['net_mAh']/r['active_h']-r['truth']) for r in block)
        d['integral_mae']=mean(abs(r['balance']-r['truth']) for r in block)
        yield d


def tables():
    r=v.records()
    cuts={k:c for policy,k,c in v.operating_points(r) if policy=='p99'}
    rows=r+v.records('random_')
    details=clocks()
    for x in rows:
        if x['end_ok'] is not None:
            x.update(details[x['cell'],x['slot'],x['shunt']])
    yield 'layers',list(layers(rows))
    yield 'exposure',list(exposure(rows))
    yield 'references',list(calibration(rows,cuts['combined']))
    yield 'contrast',list(contrasts(rows))
    yield 'omit_one',list(omitted(rows,cuts))
    yield 'random_audit',[dict(group='RT811',**v.audit(v.sample('RT811',rows)))]
    avail=[]
    alt=[]
    for g in v.GROUPS+['RT811']:
        rr=list(unguarded(v.sample(g,rows)))
        for s in ('strong','weak','normal'):
            b=[r for r in rr if r['dose']==s]
            ok=sum(abs(r['load_end_error_mV'])<=50 for r in b)
            y=[r['load_end_error_mV'] for r in b]
            charge=[abs(r['charge_end_error_mV']) for r in b]
            interp=[(r['load_box_mAh']+r['charge_box_mAh'])/r['volt_hours'] for r in b]
            d=dict(group=g,dose=s,n=len(b),load_in_band=ok,min_end_error_mV=min(y),
                   max_end_error_mV=max(y),max_charge_error_mV=max(charge),
                   counter_reset=sum(r['load_counter_resets']>0 for r in b),
                   median_interpolation_mS=median(interp),
                   median_mS=median(r['balance'] for r in b),
                   bias_mS=mean(r['balance']-r['truth'] for r in b),
                   mae_mS=mean(abs(r['balance']-r['truth']) for r in b))
            avail.append(d)
        for k in ('combined','loss','loss_delta','taper','balance'):
            alt.append(dict(group=g,**v.screening(rr,k,cuts[k])))
    yield 'all_endpoints',avail
    yield 'without_guard',alt


def verify(write=False):
    for k,rows in tables():
        p=v.HERE/(k+'.csv')
        data=v.render(rows)
        if write:
            p.write_text(data)
        elif data!=p.read_text():
            raise ValueError('stale '+k)
        print(k,len(rows))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true')
    verify(parser.parse_args().write)
