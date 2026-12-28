"""Common-window comparisons on CY sodium-ion and Samsung 30T histories."""
from collections import defaultdict
from statistics import mean
import sys

from capacity_extract import prefix, uncertain_prefix
from cycling_energy import artifact
from voltage import table


def compare(initial,current):
    old,old_Ah,old_Wh = initial
    new,new_Ah,new_Wh = current
    q0,w0 = old[-1][:2]
    q,w = new[-1][:2]
    if min(q,q0,w,w0)<=0:
        raise ValueError('empty measurements')
    overlap = min(q,q0)
    matched = (prefix(new,overlap)-prefix(old,overlap))/overlap
    worst = uncertain_prefix(old,q,1.) if q<q0 else None
    return dict(initial_Ah=q0,initial_Wh=w0,Ah=q,Wh=w,
                counter_initial_Ah=old_Ah,counter_initial_Wh=old_Wh,
                counter_Ah=new_Ah,counter_Wh=new_Wh,
                full_mV=1000*(w/q-w0/q0),common_mV=1000*matched,
                always_shorter=bool(worst),min_earlier_V=worst[0] if worst else '',
                min_at_Ah=worst[1] if worst else '')


def observations(cohort,items,ends,filter_key=None):
    old,original = items[0]
    for visit,(r,curves) in enumerate(items[1:],1):
        if r['start']<=old['start'] or old['cell']!=r['cell'] or r['arm']!=old['arm']:
            raise ValueError('history error')
        if filter_key and not filter_key(old,r):
            continue
        for endpoint in ends:
            yield dict(cohort=cohort,endpoint=endpoint,arm=r['arm'],cell=r['cell'],
                       protocol=r['protocol'],baseline=old['record'],record=r['record'],
                       base_start=old['start'],start=r['start'],visit=visit,
                       base_cycle=old.get('cycle',''),cycle=r.get('cycle',''),
                       **compare(original[endpoint],curves[endpoint]))


def flag(r):
    full,common = float(r['full_mV']),float(r['common_mV'])
    shorter = float(r['Ah'])<float(r['initial_Ah'])
    raised = full>1e-6
    lower = common< -1e-6
    robust = -1.
    if r['always_shorter']=='True':
        robust = min(full,1000*(float(r['min_earlier_V'])-float(r['Wh'])/float(r['Ah'])))/2
    return dict(shorter=shorter,full_up=raised,matched_down=lower,
                reversal=shorter and raised and lower,opposite=full< -1e-6 and common>1e-6,
                ties=abs(full)<=1e-6 or abs(common)<=1e-6,
                robust_1=robust>1,robust_2=robust>2,robust_5=robust>5)


def grouping(rows):
    groups = defaultdict(lambda:defaultdict(list))
    for r in rows:
        groups[r['cohort'],r['endpoint'],r['arm']][r['cell']].append(r)
    for (cohort,end,arm),cells in groups.items():
        yield dict(cohort=cohort,endpoint=end,arm=arm), cells


def frequencies(rows):
    for keys,cells in grouping(rows):
        for name,block in [('all',cells)]+[(k,{k:v}) for k,v in cells.items()]:
            groups = [[flag(r) for r in v] for v in block.values()]
            counts = {k:sum(x[k] for g in groups for x in g) for k in groups[0][0]}
            fractions = {k+'_pct':100*mean(mean(x[k] for x in g) for g in groups)
                         for k in ('reversal','robust_1','robust_2','robust_5')}
            win = sum(sum(x['robust_1'] for x in g)>=2 for g in groups)
            yield dict(**keys,cell=name,cells=len(groups),later=sum(map(len,groups)),
                       **counts,**fractions,cells_two_robust=win,
                       frequent=(2*win>=len(groups) and fractions['robust_1_pct']>=20)
                       if name=='all' else '')



def event(seq,values):
    """A crossing needs a second successive retained measurement below threshold."""
    if len(seq)!=len(values) or not seq:
        raise ValueError('inconsistent visit count')
    first = next((i for i,x in enumerate(values) if x<.8),None)
    j = next((i for i in range(len(seq)-1) if max(values[i:i+2])<.8),None)
    out = dict(confirmed=j is not None)
    for key in ('start','cycle'):
        for label in ('first','prior','cross','known'):
            val = ''
            if label=='first':
                if first is not None:
                    val = seq[first][key]
            elif j is not None:
                if label=='prior':
                    val = seq[j-1][key] if j else seq[0]['base_'+key]
                else:
                    val = seq[j+(label=='known')][key]
            out[label+'_'+key] = val
    return out


def life(rows):
    for keys,cells in grouping(rows):
        for cell,seq in cells.items():
            if len({r['baseline'] for r in seq})!=1 or any(
                    a['start']>=b['start'] for a,b in zip(seq,seq[1:])):
                raise ValueError('unstable baseline or chronology')
            for k in ('','counter_'):
                if k and keys['endpoint'] in ('2.0','2.5','trapezoid'):
                    continue
                q,w = ([float(r[k+m])/float(r[k+'initial_'+m]) for r in seq]
                       for m in ('Ah','Wh'))
                gap = [100*(e-a) for e,a in zip(w,q)]
                peak = max(range(len(seq)),key=lambda i:abs(gap[i]))
                a,b = event(seq,q),event(seq,w)
                x,y = a['cross_start'],b['cross_start']
                if not x or not y:
                    order = 'Ah_only' if x else 'Wh_only' if y else 'both_censored'
                else:
                    order = 'Ah_first' if x<y else 'Wh_first' if y<x else 'same'
                yield dict(**keys,cell=cell,protocol=seq[0]['protocol'],
                           meter='counter' if k else 'integral',
                           base_start=seq[0]['base_start'],end_start=seq[-1]['start'],
                           base_cycle=seq[0]['base_cycle'],end_cycle=seq[-1]['cycle'],
                           later=len(seq),final_Ah_pct=100*q[-1],final_Wh_pct=100*w[-1],
                           max_abs_pp=abs(gap[peak]),signed_pp=gap[peak],peak_start=seq[peak]['start'],
                           over_two=sum(abs(x)>2 for x in gap),order=order,
                           **{'Ah_'+k:v for k,v in a.items()},**{'Wh_'+k:v for k,v in b.items()})


def concordance(rows):
    index = defaultdict(dict)
    for r in rows:
        if r['cohort'] in ('paired','complete'):
            index[r['endpoint'],r['arm']][r['record']] = flag(r)
    for (end,arm),left in index.items():
        for (other,repeat),right in index.items():
            if not ((end==other and arm=='1' and repeat=='2') or
                    (end!=other and end in ('cc','right') and arm==repeat)):
                continue
            if left.keys()!=right.keys():
                raise ValueError('unmatched visits')
            for flagname in ('full_up','matched_down','reversal','robust_1','robust_2','robust_5'):
                pairs = [(left[r][flagname],right[r][flagname]) for r in left]
                yield dict(endpoint=end,arm=arm,other_endpoint=other,other_arm=repeat,flag=flagname,
                           both=pairs.count((True,True)),left_only=pairs.count((True,False)),
                           right_only=pairs.count((False,True)),neither=pairs.count((False,False)))


def subset(rows):
    lookup = {(r['record'],r['arm']):r for r in table('sodium_window_audit')}
    for r in rows:
        if r['cohort']=='paired' and r['endpoint'] in ('cc','hold'):
            a,b = (lookup[r[k],r['arm']] for k in ('baseline','record'))
            if abs(float(a['start_C'])-float(b['start_C']))<=2:
                yield dict(r,cohort='temp')
            if a['channel']==b['channel']:
                yield dict(r,cohort='channel')


def run(name,write=False):
    rows = table(name+'_comparisons')
    if name=='sodium_window':
        rows += list(subset(rows))
    for key,fn in [('frequency',frequencies),('life',life),('agreement',concordance)]:
        artifact(key,list(fn(rows)),write,name)


if __name__=='__main__':
    for name in ('sodium_window','duque'):
        run(name,'--write' in sys.argv)
