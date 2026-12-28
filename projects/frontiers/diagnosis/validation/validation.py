"""F16. Offline challenge of a two-phase battery measurement. Standard library."""
import argparse
from collections import Counter,defaultdict
import csv
import io
from math import ceil
from pathlib import Path
from statistics import mean,median

HERE=Path(__file__).resolve().parent
GROUPS=['CC811_fit','CC811','CC523','DST811','DST523','DST811_no45']
METHODS=('combined','loss','loss_delta','voltage_delta','balance','taper','span_ratio','span_s','tau_s')


def measurements(prefix=''):
    with (HERE/(prefix+'features.csv')).open() as f:
        rows=list(csv.DictReader(f))
    if len(rows)!=(28 if prefix else 1568):
        raise ValueError('coverage changed')
    for r in rows:
        for k,v in r.items():
            if k in ('group','status'):
                continue
            r[k]=int(v) if k in ('cell','slot','shunt') else (float(v) if v else None)
        r['truth']=1000/r['slot'] if r['shunt'] else 0.
        r['dose']='normal' if not r['shunt'] else ('strong' if r['slot']<=100 else 'weak')
    return rows


def metrics(r,ref):
    """Predictor features only. No slot, file identifier, raw origin, label or gap."""
    q,z,j,h=[r[k] for k in ['charge_mAh','net_mAh','volt_hours','active_h']]
    a=100*z/q
    out=dict(loss=a,balance=z/j,time=z/(3.7*h),fixed=10*a*2.9/7.4,
             counter=r['counter_net_mAh']/j,
             loss_delta=a-100*ref['net_mAh']/ref['charge_mAh'])
    if r['loaded_drop_mV'] is not None and ref['loaded_drop_mV'] is not None:
        out['voltage_delta']=r['loaded_drop_mV']-ref['loaded_drop_mV']
    if r['ratio'] is not None:
        out.update(taper=100*(r['ratio']-1),span_ratio=100*(r['relative_duration']-1),
                   span_s=r['duration_s'],tau_s=r['tau_s'],single=r['single_mS'])
        out['combined']=a+out['taper']/8
        for s,label in [(-1,'low'),(1,'high')]:
            c=100*(1-(1-a/100)*(1-s*.001)/(1+s*.001))
            out['combined_'+label]=c+12.5*(r['ratio_'+label]-1)
    return out


def oracle(rows):
    """Smallest L1 error of any nondecreasing function of loss on these labels.

    A minimizer exists at target values. Enforce a common answer for tied inputs.
    """
    grouped=defaultdict(list)
    for r in rows:
        grouped[r['loss']].append(r['truth'])
    levels=sorted(set(r['truth'] for r in rows))
    prev=[0.]*len(levels)
    for loss in sorted(grouped):
        now=[]
        best=float('inf')
        for old,value in zip(prev,levels):
            best=min(best,old)
            now.append(best+sum(abs(t-value) for t in grouped[loss]))
        prev=now
    return min(prev)/len(rows)


def sizing(records):
    for dose in ('strong','weak','normal'):
        rows=[r for r in records if r['dose']==dose and r['end_ok']]
        if not rows:
            continue
        cols=dict(dose=dose,n=len(rows),n_cells=len(set(r['cell'] for r in rows)),
                  oracle_loss_mae=oracle(rows))
        for m in ('balance','time','fixed','counter','single'):
            errors=[r[m]-r['truth'] for r in rows if m in r and
                    not (m=='counter' and r['group'].startswith('DST'))]
            cols[m+'_n']=len(errors)
            cols[m+'_bias']=mean(errors) if errors else None
            cols[m+'_mae']=mean(map(abs,errors)) if errors else None
            cols[m+'_medae']=median(map(abs,errors)) if errors else None
        yield cols


def sample(g,rows):
    return [r for r in rows if (r['group']==g or
            (g=='DST811_no45' and r['group']=='DST811' and r['cell']!=45))]


def operating_points(rows):
    ordinary=[r for r in rows if r['group']=='CC811_fit' and r['common'] and not r['shunt']]
    for key in METHODS:
        values=sorted(r[key] for r in ordinary)
        for name,p in [('p99',.99),('maximum',1.)]:
            yield name,key,values[ceil(p*(len(values)-1))]


def roc_score(pos,neg,key):
    if not pos or not neg:
        return None
    return sum((a[key]>b[key])+.5*(a[key]==b[key]) for a in pos for b in neg)/(len(pos)*len(neg))


def screening(records,key,cut):
    rows=[r for r in records if r['common']]
    neg=[r for r in rows if not r['shunt']]
    out=dict(method=key,threshold=cut)
    for dose in ('normal','strong','weak'):
        block=[r for r in rows if r['dose']==dose]
        out[dose+'_n']=len(block)
        out[dose+'_alerts']=sum(r[key]>cut for r in block)
        if dose!='normal':
            out[dose+'_auc']=roc_score(block,neg,key)
    return out


def sensitivity(records,c):
    out={}
    for dose in ('normal','strong','weak'):
        b=[r for r in records if r['dose']==dose and r['common']]
        out[dose+'_n']=len(b)
        for name,k in [('certain','combined_low'),('observed','combined'),('possible','combined_high')]:
            out[dose+'_'+name]=sum(r[k]>c for r in b)
    return out


def mechanisms(records):
    for dose in ('normal','strong','weak'):
        # all valid CV tapers, no use of discharge to judge these model tests
        rows=[r for r in records if r['dose']==dose and r['status']=='ok']
        d=dict(dose=dose,n=len(rows),
               bend=sum(int(r['violates']) for r in rows),
               bend_stress=sum(int(r['violates_stress']) for r in rows))
        for key,threshold in [('scale_nominal',1.),('scale_upper',1.),('scale_if95',.90)]:
            order=[r for r in rows if r[key] is not None]
            d[key+'_ordered']=len(order)
            d[key+'_rejected']=sum(r[key]<threshold-1e-7 for r in order)
        yield d


def audit(records):
    valid=[r for r in records if r['end_ok'] is not None]
    out=dict(files=len(records),excluded=len(records)-len(valid),analysed=len(valid),
             missing_span=sum(r['status']!='ok' for r in valid),
             terminal_failures=sum(not r['end_ok'] for r in valid),
             repeated_clock=sum(r['clock_duplicates']>0 for r in valid),
             max_gap_s=max(max(r['charge_step_s'],r['discharge_step_s']) for r in valid))
    for dose in ['normal','strong','weak']:
        b=[r for r in valid if r['dose']==dose]
        out[dose+'_n']=len(b)
        out[dose+'_zero_origin']=sum(r['start_zero']==1 for r in b)
        out[dose+'_nonzero_gap']=sum(r['gap_s']!=0 for r in b)
        out[dose+'_common']=sum(r['common'] for r in b)
    return out


def records(prefix=''):
    rows=measurements(prefix)
    refs={r['cell']:r for r in rows if not r['shunt'] and r['slot']==1000}
    for r in rows:
        if r['end_ok'] is not None:
            r.update(metrics(r,refs[r['cell']]))
        r['common']=int(r['slot']<1000 and r['end_ok']==1 and all(k in r for k in METHODS))
    return rows


def tables(rows):
    cuts=list(operating_points(rows))
    main={k:c for rule,k,c in cuts if rule=='p99'}
    sets=[(g,sample(g,rows)) for g in GROUPS]
    yield 'audit',[dict(group=g,**audit(rr)) for g,rr in sets]
    yield 'sizing',[dict(group=g,**v) for g,rr in sets for v in sizing(rr)]
    yield 'screens',[dict(group=g,rule=rule,**screening(rr,k,c))
                     for g,rr in sets for rule,k,c in cuts]
    yield 'stress',[dict(group=g,**sensitivity(rr,main['combined'])) for g,rr in sets]
    yield 'mechanism',[dict(group=g,**v) for g,rr in sets for v in mechanisms(rr)]
    pairs=[]
    for cell in sorted(set(r['cell'] for r in rows)):
        rr=[r for r in rows if r['cell']==cell]
        v=dict(group=rr[0]['group'],cell=cell)
        for dose in ('normal','strong','weak'):
            block=[r for r in rr if r['common'] and r['dose']==dose]
            v[dose+'_n']=len(block)
            for k in ('combined','loss','taper'):
                v[dose+'_'+k]=sum(r[k]>main[k] for r in block)
        for key in ('balance','time','fixed'):
            loss=[abs(r[key]-r['truth']) for r in rr if r['end_ok'] and r['dose']=='strong']
            v[key+'_mae']=mean(loss) if loss else None
        pairs.append(v)
    yield 'cells',pairs
    slots=[]
    for g,rr in sets:
        for s in sorted(set(r['slot'] for r in rr),reverse=True):
            sub=[r for r in rr if r['slot']==s and r['shunt'] and r['end_ok']]
            norm=[r for r in rr if r['slot']==s and not r['shunt'] and r['end_ok']]
            d=dict(group=g,slot=s,n_shunt=len(sub),n_normal=len(norm))
            for status,block in [('shunt',sub),('normal',norm)]:
                vals=[r['balance'] for r in block]
                d[status+'_median_mS']=median(vals) if vals else None
                d[status+'_mae']=mean(abs(r['balance']-r['truth']) for r in block) if vals else None
                d[status+'_common']=sum(r['common'] for r in block)
                for key in ('loss','combined','taper'):
                    d[status+'_'+key]=sum(r[key]>main[key] for r in block if r['common'])
            slots.append(d)
    yield 'slots',slots


def render(data):
    text=io.StringIO()
    w=csv.DictWriter(text,fieldnames=list(data[0]),lineterminator='\n')
    w.writeheader()
    for r in data:
        w.writerow({k:format(x,'.8f') if isinstance(x,float) else x for k,x in r.items()})
    return text.getvalue()


def verify(write=False):
    for name,rows in tables(records()):
        path=HERE/(name+'.csv')
        data=render(rows)
        if write:
            path.write_text(data)
        elif path.read_text()!=data:
            raise ValueError('stale '+str(path))
        print(name,len(rows))


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--write',action='store_true')
    verify(ap.parse_args().write)
