"""A46–50. Within-schedule comparisons and sensitivity to reference and repeat."""
from collections import defaultdict
from datetime import datetime
from statistics import mean
import sys

from cycling_energy import artifact
from order import bounds
from voltage import table

RATES = ('half','one','two')
PREFIXES = (.75,1.,1.5)
EPS = 1e-7


def schedule(audit):
    batch = defaultdict(list)
    for r in audit:
        if not r['duplicate_of']:
            batch[r['cell'],int(r['folder'])].append(r)
    last = {}
    for (cell,folder),rows in sorted(batch.items()):
        rows.sort(key=lambda r:r['start'])
        roles = [r['role'] for r in rows]
        if (rows[0]['start']<=last.get(cell,'') or len(roles)!=len(set(roles))
                or any(a['end']>=b['start'] for a,b in zip(rows,rows[1:]))):
            raise ValueError('overlap or duplicate role')
        last[cell] = rows[-1]['end']
        early = [r for r in rows if r['role'].startswith('a')]
        other = {r['role']:r for r in rows}
        ordered = early+[other[k] for k in ('one','two') if k in other]
        if (not early or rows[:len(ordered)]!=ordered or
                any(int(a['cycle'])>=int(b['cycle']) for a,b in zip(ordered,ordered[1:]))):
            raise ValueError(('visit order',cell,folder,roles))
        visits = dict(first=early[0],half=early[-1],one=other.get('one'),two=other.get('two'))
        yield cell,folder,visits


def reason(visits,role='half'):
    issues = []
    for k in (role,'one','two'):
        row = visits[k]
        if row is None:
            issues.append('missing '+k)
        elif row['excluded']:
            issues.append(k+' '+row['excluded'])
    return '|'.join(issues)


def temperatures(v):
    selected = [v[k] for k in RATES]
    if any(not r or int(r['bad_temp']) for r in selected):
        return None
    t = [float(r['start_C']) for r in selected]
    return max(t)-min(t)


def visits(audit):
    for cell,folder,v in schedule(audit):
        def gap(k,l):
            if not v[k] or not v[l]:
                return ''
            return (datetime.fromisoformat(v[l]['start'])-datetime.fromisoformat(v[k]['end'])).total_seconds()/3600
        yield dict(cell=cell,folder=folder,cycle=v['one']['cycle'] if v['one'] else '',
                   **{k:r['record'] if r else '' for k,r in v.items()},
                   repeat=v['first'] is not v['half'],primary_skip=reason(v),
                   first_skip=reason(v,'first'),start_span_C=temperatures(v),
                   half_to_one_h=gap('half','one'),one_to_two_h=gap('one','two'))


def compact(v):
    def gap(k,l):
        return (datetime.fromisoformat(v[l]['start'])-datetime.fromisoformat(v[k]['end'])).total_seconds()
    return max(gap('half','one'),gap('one','two'))<=4*3600


def cohorts(audit):
    histories = defaultdict(list)
    for cell,folder,v in schedule(audit):
        histories[cell].append(v)
    for cell,group in histories.items():
        primary = [(i,v) for i,v in enumerate(group) if not reason(v)]
        for name,batch in (
            ('primary',primary),('second',primary[1:]),
            ('compact',[(i,v) for i,v in primary if compact(v)]),
            ('first',[(i,dict(v,half=v['first'])) for i,v in enumerate(group) if not reason(v,'first')]),
            ('temperature',[(i,v) for i,v in primary if temperatures(v) is not None]),
            ('matched',[(i,v) for i,v in primary if temperatures(v) is not None and temperatures(v)<=2]),
            ('both',[(i,v) for i,v in primary if v['first'] is not v['half'] and not reason(v,'first')]),
            ('counter',primary),('trapezoid',primary),('adjacent',primary)):
            yield name,cell,batch


def event(batch,ratios,adjacent):
    lows = [i for i,x in enumerate(ratios) if x<.8]
    j = next((i for i in lows if i+1 in lows and
              (not adjacent or batch[i+1][0]==batch[i][0]+1)),None)
    out = {}
    for key,index in [('low',lows[0] if lows else None),('previous',j-1 if j else None),
                      ('cross',j),('known',j+1 if j else None)]:
        for suffix in ('folder','cycle','start'):
            out[key+'_'+suffix] = batch[index][1]['one'][suffix] if index is not None else ''
    return out


def lifetime(audit):
    for name,cell,batch in cohorts(audit):
        method = name if name in ('counter','trapezoid') else 'right'
        for rate in RATES:
            seq = [v[rate] for i,v in batch]
            result = dict(cohort=name,cell=cell,rate=rate,visits=len(seq),
                          reference=batch[0][1]['one']['cycle'],end=batch[-1][1]['one']['cycle'])
            for m in ('Ah','Wh'):
                values = [float(r[method+'_'+m]) for r in seq]
                retention = [x/values[0] for x in values]
                result['final_'+m+'_pct'] = 100*retention[-1]
                found = event(batch,retention,name=='adjacent')
                result.update({m+'_'+k:v for k,v in found.items()})
            a,w = result['Ah_cross_cycle'],result['Wh_cross_cycle']
            yield dict(**result,Ah_minus_Wh_labels=int(a)-int(w) if a and w else '',
                       right_censored='|'.join(k for k in ('Ah','Wh') if not result[k+'_cross_cycle']))


def ratio(r,base,m):
    a,b = bounds(r),bounds(base)
    lo,hi = ('qlo','qhi') if m=='Ah' else ('wlo','whi')
    return (float(r['right_'+m])/float(base['right_'+m]),
            getattr(a,lo)/getattr(b,hi),getattr(a,hi)/getattr(b,lo))


def penalties(audit):
    parts = {(r['cell'],r['folder']):r for r in table('rates_parts')}
    for name,cell,batch in cohorts(audit):
        if name!='primary':
            continue
        ref = batch[0][1]
        initial = parts[cell,ref['one']['folder']]
        for i,(_,v) in enumerate(batch[1:],1):
            one = v['one']
            p = parts[cell,one['folder']]
            out = dict(cell=cell,folder=one['folder'],cycle=one['cycle'],final=i==len(batch)-1)
            for m in ('Ah','Wh'):
                a,lo,hi = ratio(v['half'],ref['half'],m)
                b,low,high = ratio(v['two'],ref['two'],m)
                out.update({m+'_pp':100*(a-b),m+'_lo_pp':100*(lo-high),m+'_hi_pp':100*(hi-low)})
            for k in ('shared','tail'):
                def fraction(rate):
                    return float(p[rate+'_'+k+'_Wh'])/float(ref[rate]['right_Wh'])
                out[k+'_pp'] = 100*(fraction('two')-fraction('half'))
                col = 'rates_'+k+'_Wh'
                out['change_'+k+'_Wh'] = float(p[col])-float(initial[col])
            if abs(out['shared_pp']+out['tail_pp']-out['Wh_pp'])>1e-6:
                raise ValueError('retention decomposition')
            yield out


def contrast(pp,v,x):
    rows = [pp[v[k]['record'],x] for k in RATES]
    if any(not z['lo_V'] for z in rows):
        raise ValueError('unsupported prefix')
    def interval(weights):
        def combine(a,b):
            return 1000*sum(w*float(r[a if w>0 else b]) for w,r in zip(weights,rows))
        return (combine('mean_V','mean_V'),combine('lo_V','hi_V')-EPS*1000,
                combine('hi_V','lo_V')+EPS*1000)
    return interval((1,0,-1)),interval((-2/3,1,-1/3))


def comparisons(audit):
    pp = {(r['record'],float(r['x_Ah'])):r for r in table('rates_prefix')}
    for name,cell,batch in cohorts(audit):
        if name not in ('primary','first','second','matched','compact'):
            continue
        for x in PREFIXES:
            ref = contrast(pp,batch[0][1],x)[0]
            for i,(_,v) in enumerate(batch):
                one = v['one']
                (d,l,u),(err,low,high) = contrast(pp,v,x)
                same = v['first']['record']==v['half']['record']
                repeat = ''
                if not same and not v['first']['excluded']:
                    repeat = 1000*(float(pp[v['first']['record'],x]['mean_V'])-
                                   float(pp[v['half']['record'],x]['mean_V']))
                T = [pp[v[k]['record'],x]['at_C'] for k in RATES]
                diff = float(T[-1])-float(T[0]) if all(T) and temperatures(v) is not None else ''
                yield dict(cohort=name,cell=cell,folder=one['folder'],cycle=one['cycle'],x_Ah=x,
                           first=i==0,final=i==len(batch)-1,repeat_mV=repeat,two_minus_half_C=diff,
                           spread_mV=d,spread_lo=l,spread_hi=u,growth_mV=d-ref[0],
                           growth_lo=l-ref[2] if i else 0.,growth_hi=u-ref[1] if i else 0.,
                           residual_mV=err,error_lo=low,error_hi=high,
                           excludes_line=low>0 or high<0)


def stats(rows):
    groups = defaultdict(lambda:defaultdict(list))
    for r in rows:
        groups[r['cohort'],r['x_Ah']][r['cell']].append(r)
    for (name,x),cases in groups.items():
        for cell,block in [('all',cases)]+[(k,{k:v}) for k,v in cases.items()]:
            groups_here = list(block.values())
            all_rows = [r for g in groups_here for r in g]
            late = [r for r in all_rows if not r['first']]
            last = [r for r in all_rows if r['final']]
            yield dict(cohort=name,x_Ah=x,cell=cell,cases=len(block),visits=len(all_rows),
                       rejects=sum(r['excludes_line'] for r in all_rows),
                       initial_rejects=sum(g[0]['excludes_line'] for g in groups_here),
                       final_rejects=sum(r['excludes_line'] for r in last),
                       mae_mV=mean(mean(abs(r['residual_mV']) for r in g) for g in groups_here),
                       bias_mV=mean(mean(r['residual_mV'] for r in g) for g in groups_here),
                       max_abs_mV=max(abs(r['residual_mV']) for r in all_rows),
                       later_positive=sum(r['growth_mV']>0 for r in late),
                       later_robust=sum(r['growth_lo']>0 for r in late),
                       final_growth_mV=mean(r['growth_mV'] for r in last),
                       final_robust=sum(r['growth_lo']>0 for r in last))


def run(write=False):
    audit = table('rates_audit')
    cases = list(comparisons(audit))
    for tag,rows in [('visits',visits(audit)),('life',lifetime(audit)),('retention',penalties(audit)),
                     ('contrast',cases),('summary',stats(cases))]:
        artifact(tag,list(rows),write,'rates')


if __name__=='__main__':
    run('--write' in sys.argv)
