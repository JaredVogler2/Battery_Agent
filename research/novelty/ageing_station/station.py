"""Exploratory comparison of elapsed clocks and wall-clock headers.

Read the two bundled reductions, optionally compare to fresh source reductions.
No command state is interpreted as a documented equipment status.
"""
from collections import Counter
import csv
from datetime import datetime, timedelta
from itertools import combinations
from pathlib import Path
from zoneinfo import ZoneInfo
import argparse
import json

HERE=Path(__file__).resolve().parent
BERLIN=ZoneInfo('Europe/Berlin')
DELAYS=(1,10,30,600)
ANCHORS=('from_start','from_end','stretch')


def table(folder,n):
    with (folder/(n+'.csv')).open() as f:
        return list(csv.DictReader(f))


def record(row):
    d={k:int(v) for k,v in row.items() if k not in ('record','cell','channel','start','end','elapsed_s')}
    for k in ('start','end'):
        d[k]=datetime.fromisoformat(row[k])
    a,b=d['start'],d['end']
    name=row['channel'].split()
    d.update(record=row['record'],id=row['record'].split('_')[-1].split('.')[0],
             unit=name[0] if name[0].isdigit() else None,channel=row['channel'],cell=row['cell'],
             elapsed_s=float(row['elapsed_s']))
    d['gap']=(b-a).total_seconds()-d['elapsed_s']
    d['dst']=(b.replace(tzinfo=BERLIN).utcoffset()-a.replace(tzinfo=BERLIN).utcoffset()).total_seconds()
    d['adjusted']=d['gap']-d['dst']
    return d


def event(m,d):
    t=float(m['t_s'])
    same=m['prev_line']==m['line'] and m['prev_cmd']==m['cmd']
    repeat=m['prev_id']==m['id']
    skip=int(m['id'])>int(m['prev_id'])+1
    state=m['prev_state']=='1' and m['state']=='4'
    roll=float(m['back_mAh'])>1
    special=(m['prev_line'],m['line'],m['prev_cmd'],m['cmd'])==('19','21','Pause','CalcOnce')
    return dict(**d,from_start=d['start']+timedelta(seconds=t),
                from_end=d['end']-timedelta(seconds=d['elapsed_s']-t),
                stretch=d['start']+(d['end']-d['start'])*(t/d['elapsed_s']),
                same=same,repeated=repeat,skip=skip,state=state,roll=roll,
                primary=same and repeat and state and roll,
                skip_step=same and skip,normal=special and skip)


def simultaneous(a,b):
    return (a['unit'] is not None and a['unit']==b['unit'] and a['channel']!=b['channel']
            and max(a['start'],b['start'])<min(a['end'],b['end']))


def nearby(events):
    pairs=[(a,b) for a,b in combinations(events,2) if simultaneous(a,b)]
    result={'events':len(events),'overlapping_pairs':len(pairs)}
    for axis in ANCHORS:
        values=sorted((abs((a[axis]-b[axis]).total_seconds()),a['id'],b['id']) for a,b in pairs)
        result[axis]=dict(counts=[sum(d<=k for d,_,_ in values) for k in DELAYS],
                          closest=values[0] if values else None)
    return result


def paired_windows(events,records):
    """Anchor gaps and archive coverage on each distinct-channel pair."""
    for a,b in combinations(events,2):
        if not simultaneous(a,b):
            continue
        x=min(e[t] for e in (a,b) for t in ANCHORS)
        y=max(e[t] for e in (a,b) for t in ANCHORS)
        yield dict(files=[a['id'],b['id']],first_anchor=x.isoformat(),last_anchor=y.isoformat(),
                   active_ever=[d['id'] for d in records if d['start']<=y and d['end']>=x],
                   signed_start=(a['from_start']-b['from_start']).total_seconds(),
                   signed_end=(a['from_end']-b['from_end']).total_seconds(),
                   abs_gap_s={t:abs((a[t]-b[t]).total_seconds()) for t in ANCHORS})


def common_fraction(pairs):
    """Post hoc stress. Each event receives the same fraction of its file's clock gap."""
    lines=[]
    intervals=[]
    for r in pairs:
        a=r['signed_start']
        m=r['signed_end']-a
        lines.extend([(a,m),(-a,-m)])
        left,right=sorted(((-10-a)/m,(10-a)/m))
        intervals.append([max(left,0),min(right,1)])
    candidates=[0.,1.]+[(a-b)/(n-m) for (a,m),(b,n) in combinations(lines,2) if n!=m]
    radius,f=min((max(a+m*f for a,m in lines),f) for f in candidates if 0<=f<=1)
    return dict(max_gap_s=radius,best_fraction=f,ten_second_sets=intervals)


def summarize(folder):
    records={r['record']:record(r) for r in table(folder,'records')}
    others=list(records.values())
    assert len(others)==818 and len({r['cell'] for r in others})==33
    logs=table(folder,'events')
    flagged=[event(m,records[m['record']]) for m in logs]
    for col,key in [('repeat','repeated'),('id_skip','skip'),('one_four','state'),('rollback','roll')]:
        assert sum(d[col] for d in others)==sum(e[key] for e in flagged)
    primary=[e for e in flagged if e['primary']]
    selected={e['record'] for e in primary}
    hits=[e for e in primary if e['id'] in ('9494','9496')]
    assert len(hits)==2
    coreStart=min(e[a] for e in hits for a in ANCHORS)
    coreEnd=max(e[a] for e in hits for a in ANCHORS)
    stats={'status':Counter(),'checks':{},'anomalies':[]}
    pairs=[(r,s) for r,s in combinations(others,2) if simultaneous(r,s)]
    stats['status'].update(dict(files=len(others),adjacent=sum(d['rows']-1 for d in others),
                               explicit_tester=sum(bool(d['unit']) for d in others),
                               available_pairs=len(pairs),primary_pairs=sum(
                                   r['record'] in selected and s['record'] in selected for r,s in pairs)))
    for col in 'rows same_step directional elapsed_back elapsed_equal step_back repeat id_back id_skip one_four rollback state_four timer_mismatch'.split():
        stats['status'][col]=sum(d[col] for d in others)
    stats['events']=len(flagged)
    stats['events_outside_1_to_4']=sum(not r['state'] for r in flagged)
    stats['primary_records']=sorted(selected)
    stats['active_March']=[d['record'] for d in others if d['start']<=coreEnd and d['end']>=coreStart]
    for k in ('primary','state','roll','repeated','skip_step','normal'):
        stats['checks'][k]=nearby([e for e in flagged if e[k]])
    stats['paired_windows']=list(paired_windows([e for e in flagged if e['state']],others))
    stats['common_fraction']=common_fraction(stats['paired_windows'])
    for key in ('gap','adjusted'):
        stats[key]=Counter('primary' if r['record'] in selected else 'other' for r in others if abs(r[key])>120)
    stats['dst']=sum(d['dst']!=0 for d in others)
    stats['dst_large']=sum(d['dst']!=0 and abs(d['adjusted'])>120 for d in others)
    for d in others:
        if abs(d['adjusted'])>120 or d['record'] in selected:
            stats['anomalies'].append([d['id'],round(d['gap'],3),d['one_four'],d['rollback'],d['repeat'],d['id_skip']])
    stats['time_anchors']=[[r['id'],*[r[k].isoformat() for k in ANCHORS]] for r in flagged if r['state']]
    return stats


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--folder',type=Path,default=HERE)
    parser.add_argument('--save',action='store_true')
    args=parser.parse_args()
    result=json.dumps(summarize(args.folder),indent=2,sort_keys=True)+'\n'
    if args.save:
        (args.folder/'summary.json').write_text(result)
    elif result!=(HERE/'summary.json').read_text():
        raise ValueError('different summary')
    print(result)
