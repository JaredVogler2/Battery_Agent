"""Post-challenge comparators. Never classify the battery's internal condition."""
from collections import defaultdict
import argparse
from statistics import median
from math import fsum
from intervals import Step,combine,minimum_capacity,solve
from study import records,bounds,pairs
from extract import check
from schedule import cui_data,cui_steps
from events import budget


def upper(rows,capacity):
    s=combine(rows)
    return (capacity+s.high)/s.vmin if s.vmin>0. else None


def compare(meta,rows,a):
    base=[bounds(r) for r in rows]
    cap=1320.
    starts=[i+1 for i,x in enumerate(rows) if x['leg']==1]
    ends=[i+1 for i,x in enumerate(rows) if x['leg']==-1]
    if not starts or not ends or ends[-1]<=starts[0]:
        raise ValueError('no anchor test')
    anchored=[upper(base[starts[0]:j],cap) for j in ends if j>starts[0]]
    single=[upper([base[j-1]],cap) for j in ends]
    combined=[]
    for r in rows:
        h=bounds(r,'current_hull')
        v=bounds(r,'voltage_range')
        e=bounds(r,'offset_3')
        x=bounds(r)
        combined.append(Step(h.low+e.low-x.low,h.high+e.high-x.high,
                             v.vmin,v.vmax,x.sink,x.hours))
    c=solve(combined,1650.)
    ref=solve(base,cap)
    if ref.high<0 or min(*single,*anchored)<ref.high-1.e-7:
        raise ValueError('comparator order')
    strict=int(a['largest_wall_jump_s']<=2 and not a['bad_current_envelope'])
    return dict(**meta,strict=strict,all_mS=ref.high,whole_mS=upper(base,cap),
                first_to_last_mS=anchored[-1],first_to_any_mS=min(anchored),
                best_single_mS=min(single),combined_stress_mS=c.high,
                test_h=fsum(x.hours for x in base),
                terminal_imbalance_mS=fsum(r['charge']-r['discharge'] for r in rows)/fsum(r['Vh'] for r in rows))


def groups(controls):
    yield 'all',controls
    yield 'strict',[r for r in controls if r['strict']]
    yield 'transfer',[r for r in controls if r['cohort']=='transfer']
    yield 'strict_transfer',[r for r in controls if r['cohort']=='transfer' and r['strict']]


def sequences(name,group,b,outcomes):
    # Whole series, any single observed pair and accumulated charge inventory
    # use the same denominator of independent histories within each archive.
    for cutoff in [5.5,11.,55.]:
        initial=[]
        pairs=[]
        prefix=[]
        history=[]
        single=[]
        for steps,met,capacity in b:
            high=[x for x in met if x>cutoff]
            pairs.append(len(high))
            initial.append(max(met)>cutoff)
            q=sum(r['net'] for r in steps)
            j=sum(r['Vh'] for r in steps)
            prefix.append(q/j)
            ns=budget([r['steps'] for r in steps],capacity,cutoff)
            history.append(ns[-1])
            single.append(any(budget([r['steps']],capacity,cutoff)[0] for r in steps))
        outcomes.append(dict(source=name,group=group,base=cutoff,n=len(b),
                  histories_any_direct=sum(initial),pairs_above=sum(pairs),
                  full_direct=sum(x>cutoff for x in prefix),min_direct=min(prefix),max_direct=max(prefix),
                  isolated=sum(single),history=sum(bool(k) for k in history),
                  conflicts=sum(k is None for k in history)))


def tables():
    comparisons=[]
    raw=[]
    for m,rows,a in records():
        if not m['eligible']:
            continue
        comparisons.append(compare(m,rows,a))
        legs=[bounds(r) for r in rows]
        paired=pairs(rows,legs)
        # Group every segment, including any partial edge for the envelope test.
        # For the simple individual-pair comparison require adjacent + and -.
        episodes=[]
        start=0
        for j,r in enumerate(rows,1):
            if r['leg']==-1 or j==len(rows):
                episodes.append(dict(net=fsum(t['charge']-t['discharge'] for t in rows[start:j]),
                           Vh=fsum(t['Vh'] for t in rows[start:j]),steps=legs[start:j]))
                start=j
        raw.append((episodes,[p['meter_mS'] for p in paired],1320.))
    yield 'comparisons',comparisons
    out=[]
    for tag,b in groups(comparisons):
        for key in ('all_mS','whole_mS','first_to_last_mS','first_to_any_mS',
                    'best_single_mS','combined_stress_mS'):
            vals=[r[key] for r in b]
            out.append(dict(group=tag,method=key,n=len(b),median_mS=median(vals),
                       min_mS=min(vals),max_mS=max(vals),exclude_5=sum(0<=v<5 for v in vals),
                       exclude_10=sum(0<=v<10 for v in vals),exclude_20=sum(0<=v<20 for v in vals),
                       equal_optimum=sum(abs(r[key]-r['all_mS'])<1e-7 for r in b)))
    yield 'comparison_summary',out
    outcomes=[]
    sequences('CALCE','all',raw,outcomes)
    seq=defaultdict(list)
    for cell,rr in cui_data().items():
        if len(rr)!=28:
            continue
        code=rr[0]['group']
        cap=1.2*(2400 if '523' in code else 2700)
        s=[x for x,c in cui_steps(rr,'anonymous')]
        episodes=[dict(net=float(row['net_mAh']),Vh=float(row['volt_hours']),steps=s[i*2:i*2+2])
                  for i,row in enumerate(rr)]
        rec=(episodes,[r['net']/r['Vh'] for r in episodes],cap)
        seq[code].append(rec)
        seq['all'].append(rec)
    for name in sorted(seq):
        sequences('Cui',name,seq[name],outcomes)
    yield 'screen_comparison',outcomes


def verify(write=False):
    for name,rows in tables():
        check(name,rows,write)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--write',action='store_true')
    verify(p.parse_args().write)
