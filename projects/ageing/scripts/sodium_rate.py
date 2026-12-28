"""A60–63. Compare charge-registered sodium-ion voltages within serial."""
from collections import defaultdict
from statistics import mean
import sys

from cycling_energy import artifact
from shift_window import WIDTHS, OFFSETS
from voltage import table

WEIGHTS = dict(G=dict(slow=1,second=-1),first=dict(slow=1,first=-1),
               Hs=dict(charge=1,slow=-1),K=dict(charge=1,second=-1),
               excess=dict(slow=2,second=-1,charge=-1))
PAD = 1e-7  # V, outward beyond table rounding


def contrast(rows,weights):
    """Outward box in mV. Combine coefficients before applying errors."""
    point = lo = hi = 0.
    for role,k in weights.items():
        row = rows[role]
        a,b,c = (float(row[x]) for x in ('lo_V','nominal_V','hi_V'))
        if not a<=b<=c:
            raise ValueError('invalid bounds')
        point += k*b
        l,h = sorted((k*(a-PAD),k*(c+PAD)))
        lo,hi = lo+l,hi+h
    return tuple(1000*z for z in (point,lo,hi))


def changes(old,new,full=True):
    entries = {}
    for name,weights in WEIGHTS.items():
        if not full and name!='G':
            continue
        v0,l0,h0 = contrast(old,weights)
        v,l,h = contrast(new,weights)
        entries[name] = (v-v0,l-h0,h-l0)
    y,a,b = contrast(old,WEIGHTS['G'])
    z,c,d = contrast(new,WEIGHTS['G'])
    out = dict(initial_mV=y,current_mV=z)
    for key,(nominal,lo,hi) in entries.items():
        out[key+'_mV'] = nominal
        out[key+'_lo'] = lo
        out[key+'_hi'] = hi
    if full:
        _,e,f = contrast(old,WEIGHTS['first'])
        _,g,h = contrast(new,WEIGHTS['first'])
        out.update(either_lo=min(c,g)-max(b,f),either_hi=max(d,h)-min(a,e))
        for k,s in (('K',1),('excess',-1)):
            if abs(entries[k][0]-entries['G'][0]-s*entries['Hs'][0])>1e-7:
                raise ValueError('identity')
    return out


def population():
    traces = defaultdict(dict)
    histories = defaultdict(list)
    for row in table('sodium_rate_audit'):
        key = row['record']
        traces[key][row['role']] = row
        if row['role']=='second':
            histories[row['cell']].append(key)
    boxes = defaultdict(dict)
    for row in table('sodium_rate_windows'):
        if row['lo_V']!='':
            box = boxes[row['record'],float(row['width_Ah']),int(row['offset_mAh'])]
            box[row['role']] = row
    for batch in histories.values():
        dates = [traces[k]['second']['start'] for k in batch]
        if dates!=sorted(set(dates)):
            raise ValueError('invalid order')
    return traces,histories,boxes


def analyze():
    traces,histories,boxes = population()
    visits,final,screen = [],[],[]
    for cell,batch in histories.items():
        medium = {k:traces[k]['second'] for k in batch}
        base = dict(cell=cell,protocol=medium[batch[0]]['protocol'])
        clean = [k for k in batch if not medium[k]['paired_exclusion'] and
                 not any(r['reason'] for r in traces[k].values())]
        for width in WIDTHS:
            for name in ('primary','two_rates','all_pairs','aligned','same_channel','temperature','counter','unique_ids'):
                full = name!='two_rates'
                roles = ('first','second','charge','slow') if full else ('second','slow')
                valid = [k for k in batch if (name=='all_pairs' or not medium[k]['paired_exclusion'])
                         and all(r in boxes[k,width,50 if name=='aligned' else 0] for r in roles)]
                if name in ('counter','unique_ids'):
                    field,limit = ('back_mAh',1.) if name=='counter' else ('repeated',0.)
                    valid = [k for k in valid if all(float(r[field])<=limit for r in traces[k].values())]
                if valid and name in ('same_channel','temperature'):
                    first = valid[0]
                    if name=='same_channel':
                        valid = [k for k in valid if medium[k]['channel']==medium[first]['channel']]
                    else:
                        valid = [k for k in valid if all(
                            abs(float(traces[k][r]['start_C'])-float(traces[first][r]['start_C']))<=2
                            for r in ('second','slow'))]
                summary = dict(**base,cohort=name,width_Ah=width,total=len(batch),clean=len(clean),
                               supported=len(valid),first_record=valid[0] if valid else '',
                               last_record=valid[-1] if valid else '',last_clean=clean[-1] if clean else '',
                               last_raw=batch[-1],G_mV='',G_lo='',G_hi='')
                if len(valid)<2:
                    screen.append(summary)
                    continue
                start = valid[0]
                for k in (valid[1:] if name=='primary' else valid[-1:]):
                    origin = dict(**base,width_Ah=width,baseline=start,record=k,
                                  base_start=medium[start]['start'],start=medium[k]['start'])
                    result = changes(boxes[start,width,0],boxes[k,width,0],full)
                    if name=='primary':
                        visits.append(dict(**origin,final=k==valid[-1],**result))
                summary.update({j:result[j] for j in ('G_mV','G_lo','G_hi')})
                screen.append(summary)
                if name not in ('primary','aligned','counter','unique_ids'):
                    continue
                for h in OFFSETS:
                    m = int(h*1000)
                    a,b = boxes[start,width,m],boxes[k,width,m]
                    ok = all(r in a and r in b for r in roles)
                    fields = changes(a,b) if ok else dict.fromkeys(result,'')
                    final.append(dict(**origin,cohort=name,offset_mAh=m,supported=ok,**fields))
    return visits,final,screen


def summary(visits,final,screen):
    def report(batch,cohort,width,offset,metric):
        bycell = defaultdict(list)
        for r in batch:
            if r[metric+'_lo']!='':
                bycell[r['cell']].append(r)
        rows = sum(bycell.values(),[])
        if not rows:
            return
        def avg(key):
            return mean(mean(z[key] for z in group) for group in bycell.values())
        yield dict(cohort=cohort,width_Ah=width,offset_mAh=offset,metric=metric,
                   cells=len(bycell),comparisons=len(rows),increasing=sum(z[metric+'_lo']>0 for z in rows),
                   decreasing=sum(z[metric+'_hi']<0 for z in rows),
                   nominal_up=sum(z[metric+'_mV']>0 for z in rows) if metric!='either' else '',
                   mean_mV=avg(metric+'_mV') if metric!='either' else '',
                   mean_lo=avg(metric+'_lo'),mean_hi=avg(metric+'_hi'))
    for width in WIDTHS:
        for name in ('two_rates','all_pairs','same_channel','temperature'):
            batch = [z for z in screen if z['cohort']==name and z['width_Ah']==width]
            yield from report(batch,name,width,0,'G')
        for metric in (*WEIGHTS,'either'):
            yield from report([z for z in visits if z['width_Ah']==width],'later',width,0,metric)
            for name in ('primary','aligned','counter','unique_ids'):
                for h in OFFSETS:
                    batch = [z for z in final if z['width_Ah']==width
                             and z['cohort']==name and z['offset_mAh']==int(h*1000)]
                    yield from report(batch,name,width,int(h*1000),metric)


def run(write=False):
    tables = analyze()
    for name,data in zip(('visits','final','screen','summary'),(*tables,list(summary(*tables)))):
        artifact(name,data,write,'sodium_rate')
        print('Checked',len(data),name,'rows.')


if __name__=='__main__':
    run('--write' in sys.argv)
