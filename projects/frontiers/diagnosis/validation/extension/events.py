"""Post hoc current-accounting test for intermittent extra loads.

A returned cycle count is a necessary number of larger effective sinks in
the stated checkpoint model. It does not determine the physical cause.
"""
import argparse
from statistics import median
from extract import check
from schedule import cui_data,cui_steps,allowance

FLOORS=(0.,5.5,11.,55.)
CEILING=110.


def propagate(state,episode,ceiling,capacity):
    """Reachable interval after one multi-step episode with variable load."""
    if ceiling<0 or capacity<=0 or not episode:
        raise ValueError('invalid budget or empty event')
    if state is None:
        return None
    a,b=state
    for x in episode:
        a=max(0.,a+x.low-x.sink-ceiling*x.vmax)
        b=min(capacity,b+x.high)
        if a>b:
            return None
    return a,b


def feasible(episodes,limits,capacity):
    if len(episodes)!=len(limits):
        raise ValueError('missing load cap')
    state=(0.,capacity)
    for episode,g in zip(episodes,limits):
        state=propagate(state,episode,g,capacity)
        if state is None:
            return False
    return True


def budget(episodes,capacity,base,large=CEILING):
    """Return minimal exception count after each episode. None means conflict.

    For each exact count, all feasible allocations share their reachable
    upper inventory, so retaining the smallest reachable lower endpoint is
    lossless. Labels, current policy and absolute timestamps are not inputs.
    """
    if large<base:
        raise ValueError('out of order ceilings')
    states=[(0.,capacity)]
    results=[]
    for episode in episodes:
        new=[None]*(len(states)+1)
        for k,s in enumerate(states):
            if s is None:
                continue
            for cost,g in enumerate((base,large)):
                trial=propagate(s,episode,g,capacity)
                if trial is not None:
                    prev=new[k+cost]
                    if prev is not None and trial[1]!=prev[1]:
                        raise ValueError('upper reachability differs')
                    if prev is None or trial[0]<prev[0]:
                        new[k+cost]=trial
        states=new
        results.append(next((i for i,s in enumerate(states) if s is not None),None))
    return results


def forced(episodes,capacity,base,large=CEILING):
    """Every admissible allocation needs large capacity at these indices."""
    gs=[large]*len(episodes)
    if not feasible(episodes,gs,capacity):
        return None
    indices=[]
    for j in range(len(gs)):
        gs[j]=base
        if not feasible(episodes,gs,capacity):
            indices.append(j)
        gs[j]=large
    return indices


def blind_scores(episodes,capacity,base):
    counts=budget(episodes,capacity,base)
    fixed=forced(episodes,capacity,base)
    if (counts[-1] is None)!=(fixed is None):
        raise ValueError('feasibility disagreement')
    # A single-episode violation even with a free starting state.
    local=[i for i,episode in enumerate(episodes)
           if propagate((0.,capacity),episode,base,capacity) is None]
    if fixed is not None and not set(local)<=set(fixed):
        raise ValueError('local test requires impossible label')
    active=[i for i,n in enumerate(counts) if n is not None and n>0]
    onset=active[0]+1 if active else None
    return counts[-1],fixed,local,onset


def score(cell,raw,scale,extra):
    group=raw[0]['group']
    capacity=(2400. if '523' in group else 2700.)*scale
    unlabelled=cui_steps(raw,'anonymous',added=extra)
    s=[x for x,charge in unlabelled]
    episodes=[s[i:i+2] for i in range(0,len(s),2)]
    if len(episodes)!=28:
        raise ValueError('complete sequences only')
    for base in FLOORS:
        n,required,local,onset=blind_scores(episodes,capacity,base)
        if required is None:
            yield dict(group=group,cell=cell,factor=scale,extra_mAh=extra,base=base,ok=0,
                       minimum=None,first=None,nominal_high=None,scheduled_ok=None,
                       forced=None,forced_hits=None,forced_indices=None,
                       isolated=None,isolated_hits=None,early=None)
            continue
        # Only now consult the labels. Slots 200+ ohm are below 5.5 mS
        # even allowing the original ±5% resistance sensitivity.
        actual=[i for i,r in enumerate(raw) if int(r['shunt']) and
                1000/int(r['slot'])>base]
        permitted=[CEILING if j in actual else base for j in range(len(raw))]
        ok=feasible(episodes,permitted,capacity)
        yield dict(group=group,cell=cell,factor=scale,extra_mAh=extra,base=base,ok=1,
                   minimum=n,first=onset,nominal_high=len(actual),scheduled_ok=int(ok),
                   forced=len(required),forced_hits=len(set(required)&set(actual)),
                   forced_indices=' '.join(str(i+1) for i in required),
                   isolated=len(local),isolated_hits=len(set(local)&set(actual)),
                   early=int(onset is not None and onset<=min(actual)))


def isolated(raw,cell):
    code=raw[0]['group']
    capacity=1.2*(2400. if '523' in code else 2700.)
    pairs=cui_steps(raw,'anonymous')
    for j,r in enumerate(raw):
        first=pairs[2*j:2*j+2]
        min_frac=allowance(first,capacity)
        lowflag=int(min_frac is not None and min_frac>1+1.e-7)
        outer=first[0][0]
        lower=max(0.,(outer.low-outer.sink-capacity)/outer.vmax)
        if lowflag!=int(lower>1.e-7):
            raise ValueError('unexpected extra isolated violation')
        truth=1000/int(r['slot']) if int(r['shunt']) else 0.
        yield dict(group=code,cell=cell,slot=r['slot'],shunt=r['shunt'],
                   level='ordinary' if truth==0 else ('weak' if truth<10 else 'strong'),
                   nominal_mS=truth,lower_mS=lower,isolated=lowflag,
                   nominal_conflict=int(lower>truth+1.e-7))


def tables():
    cases=[]
    singles=[]
    for cell,raw in sorted(cui_data().items()):
        singles.extend(isolated(raw,cell))
        if len(raw)==28:
            for factor,extra in ((1.2,0.),(1.5,0.),(1.2,25.),(1.2,100.)):
                cases.extend(score(cell,raw,factor,extra))
    yield 'events',cases
    summary=[]
    for scale,extra in ((1.2,0.),(1.5,0.),(1.2,25.),(1.2,100.)):
        for base in FLOORS:
            rr=[r for r in cases if r['factor']==scale and r['extra_mAh']==extra and r['base']==base]
            for group in ['all']+sorted(set(r['group'] for r in rr)):
                b=[r for r in rr if group=='all' or r['group']==group]
                good=[r for r in b if r['ok']]
                times=[r['first'] for r in good if r['first'] is not None]
                def total(k):
                    return sum(r[k] for r in good)
                summary.append(dict(factor=scale,extra_mAh=extra,base=base,group=group,
                      cells=len(b),ok=len(good),positive=len(times),scheduled_ok=total('scheduled_ok'),
                      median_first=median(times) if times else None,early=total('early'),
                      minimum=total('minimum'),labels=total('nominal_high'),
                      isolated=total('isolated'),isolated_hits=total('isolated_hits'),
                      forced=total('forced'),forced_hits=total('forced_hits')))
    yield 'event_summary',summary
    # Only flags are saved at the individual cycle level, along with all denominators.
    yield 'isolated_flags',[r for r in singles if r['isolated']]
    isolated_stats=[]
    for tag in ['all']+sorted(set(r['group'] for r in singles)):
        for status in ('strong','weak','ordinary'):
            rows=[r for r in singles if (tag=='all' or tag==r['group']) and r['level']==status]
            isolated_stats.append(dict(group=tag,level=status,n=len(rows),
                    flags=sum(r['isolated'] for r in rows),conflicts=sum(r['nominal_conflict'] for r in rows)))
    yield 'isolated_summary',isolated_stats


def verify(write=False):
    for name,rows in tables():
        check(name,rows,write)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--write',action='store_true')
    verify(p.parse_args().write)
