"""Link a published reduction by serial and *exact discharge signatures*, then stress it."""
import argparse
import csv
from collections import Counter, defaultdict
import io
import json
import math
from statistics import fmean
import extract
from station import HERE, table

TP='00_100_1C 00_100_2C 00_100_C2 20_80_1C 00_20_1C 20_40_1C 40_60_1C 60_80_1C 80_100_1C'.split()


def inputs():
    headers={r['record']:r['start'] for r in table(HERE,'records')}
    cc={(r['record'],r['role']):float(r['step_Ah']) for r in extract.read('sodium_rate_audit')
        if r['role'] in ('first','second')}
    visits={}
    for r in table(HERE,'impact_visits'):
        name=r['record']
        v={k:float(x) for k,x in r.items() if k not in ['record','protocol','cell']}
        v.update(cell=r['cell'],name=name,tp=TP.index(r['protocol'])+1,start=headers[name])
        for i,role in enumerate(('first','second'),1):
            v[f'cc{i}']=cc[name,role]
            for k in ('integral','counter'):
                d,c=(v[f'{t}{i}_{k}_Ah'] for t in ('discharge','charge'))
                assert d>0 and c>0
                v[f'{k}{i}']=100*d/c
        visits[name]=v
    assert len(visits)==len(headers)==818
    return visits


def by_cell(rows):
    groups=defaultdict(list)
    for v in rows:
        groups[v['cell']].append(v)
    return {k:sorted(v,key=lambda r:r['start']) for k,v in sorted(groups.items())}


def join(visits):
    """One-to-one exact matches at exported precision. No visit-index assumption."""
    selected=by_cell(v for v in visits.values() if v['good_mat'])
    matched=set()
    for row in table(HERE,'impact_dma'):
        cell=row.pop('cell')
        d={k:float(x) for k,x in row.items()}
        hits=[(v,i) for v in selected[cell] for i in (1,2)
              if abs(v[f'cc{i}']+d['MaxAhStep'])<1e-9]
        assert len(hits)==1
        v,i=hits[0]
        assert v['name'] not in matched
        matched.add(v['name'])
        assert abs(v[f'discharge{i}_CC_h']-d['tStep'])<1e-8
        assert abs(d['MaxAhStep']/d['MaxAhStepAtEFC0']-d['SOH'])<1e-10
        assert abs(d['MaxAhStepAtEFC0']+selected[cell][0]['cc2'])<1e-9
        def origin(key):
            if math.isnan(d[key]):
                return 'missing'
            m=[j for j in (1,2) if abs(v[f'counter{j}']/100-d[key])<1e-8]
            return str(m[0]) if len(m)==1 else 'unresolved'
        yield dict(row=int(d['row']),cell=cell,record=v['name'],numCurve=int(d['numCurve']),
                   capacity_pass=i,first_CE_source=origin('EffAhNewFirst'),
                   second_CE_source=origin('EffAhNewSecond'),
                   raw_first_pct=v['counter1'],raw_second_pct=v['counter2'],
                   DMA_SOH_pct=100*d['SOH'],CC2_pct=100*v['cc2']/selected[cell][0]['cc2'],
                   CCCV2_pct=100*v['discharge2_counter_Ah']/selected[cell][0]['discharge2_counter_Ah'])


def means(series,method,cut):
    short=series[1:] if cut=='no_initial' else series
    if cut in ('state4','gap'):
        short=[v for v in short if not v[cut]]
    ce=[[r[f'{method}{i}'] for r in short if cut!='pass' or not r[f'state4_{i}']] for i in (1,2)]
    return [fmean(x) for x in (ce[0],ce[1],ce[0]+ce[1])]


def ranking(groups):
    def winners(metric):
        return [max(metric,key=lambda c:metric[c][j]) for j in range(3)]
    scores=[]
    for tp in range(1,10):
        subset={c:g for c,g in groups.items() if g[0]['tp']==tp}
        good,=[c for c,s in subset.items() if s[0]['good_mat']]
        n=min(map(len,subset.values()))
        for method,cut in [('counter',s) for s in ('all','pass','state4','gap','no_initial','common')]+[
                ('integral','all'),('integral','pass')]:
            met={c:means(s[:n] if cut=='common' else s,method,cut) for c,s in subset.items()}
            a,b,d=winners(met)
            scores.append(dict(TP=tp,method=method,cut=cut,curated=good,
                               first=a,second=b,both=d,curated_both_pct=met[good][-1],
                               margin_pp=met[good][-1]-max(m[-1] for c,m in met.items() if c!=good)))
    return scores


def rate(visits,cut):
    pairs=[r for r in extract.read('sodium_rate_visits') if float(r['width_Ah'])==0.5]
    keep=by_cell(r for r in pairs if not cut or not any(visits[r[k]][cut] for k in ('baseline','record')))
    last=[g[-1] for g in keep.values()]
    assert len(last)==33
    return dict(n=len(last),changes=[r['record'] for r in last if r['final']!='True'],
                mean_mV=fmean(float(r['G_mV']) for r in last),
                mean_low_mV=fmean(float(r['G_lo']) for r in last),
                clear_positive=sum(float(r['G_lo'])>0 for r in last),
                clear_negative=sum(float(r['G_hi'])<0 for r in last))


def gain_limit(visits,links,method):
    ratios=[v[f'{method}2']/v[f'{method}1'] for v in (visits[r['record']] for r in links)]
    k=math.sqrt(min(ratios))
    return 100*(k-1)/(k+1)


def crossings(links,dma):
    """Report last above, first at or below 70%. No interpolation or invented EFC."""
    out={}
    for cell in ('MJBRe001','MJBRe029','MJBRe092'):
        out[cell]={}
        for key in ('CC2_pct','CCCV2_pct'):
            points=[(float(d['EFC']),v[key]) for v,d in zip(links,dma) if v['cell']==cell]
            i=next(j for j,(_,y) in enumerate(points) if y<=70)
            assert i>0
            out[cell][key]=points[i-1:i+1]
    return out


def describe(visits,links):
    groups=by_cell(visits.values())
    dma=table(HERE,'impact_dma')
    assert all(int(d['row'])==r['row'] for d,r in zip(dma,links))
    rows=[r for r in links if r['capacity_pass']==1]
    cap=[r for r in links if r['cell']=='MJBRe001']
    mean=lambda data,k:fmean(float(r[k]) for r in data)
    def ce_stat(sub):
        vals=[v[f'counter{i}'] for v in sub for i in (1,2)]
        return dict(n=len(vals),under80=sum(x<80 for x in vals),over100=sum(x>100 for x in vals),
                    min=min(vals),max=max(vals),over110=sum(x>110 for x in vals))
    assert all((r['capacity_pass']==1)==(r['numCurve']==1)==(
        d['EffAhNewFirst']==d['EffAhNewSecond']) for r,d in zip(links,dma))
    return dict(
        threshold_70=crossings(links,dma),
        efficiency={s:ce_stat([v for v in visits.values() if s=='all' or not v[s]])
                    for s in ('all','state4','gap')},
        end_voltage={k:[f(t) for f in (min,max)] for k in ('charge','discharge')
                     for t in [[v[f'{k}{i}_end_V'] for v in visits.values() for i in (1,2)]]},
        source_counts=Counter(f"{r['capacity_pass']}/{r['first_CE_source']}/{r['second_CE_source']}" for r in links),
        unmatched=sorted({v['name'] for v in visits.values() if v['good_mat']}-{r['record'] for r in links}),
        pass_one=dict(n=len(rows),counter_gain_limit_pct=gain_limit(visits,rows,'counter'),
                      integral_gain_limit_pct=gain_limit(visits,rows,'integral'),
                      ce1_pct=mean(rows,'raw_first_pct'),ce2_pct=mean(rows,'raw_second_pct'),
                      min_difference_pp=min(r['raw_second_pct']-r['raw_first_pct'] for r in rows),
                      max_difference_pp=max(r['raw_second_pct']-r['raw_first_pct'] for r in rows),
                      mean_CE2_change_all_001_pp=mean(cap,'raw_second_pct')-100*mean(
                          [d for d in dma if d['cell']=='MJBRe001'],'EffAhNewSecond'),
                      max_abs_CC_effect_pp=max(abs(r['DMA_SOH_pct']-r['CC2_pct']) for r in rows)),
        endpoint_mismatch={v['cell']:dict(CC2_pct=100*v['cc2']/groups[v['cell']][0]['cc2'],
                                   CCCV2_pct=100*v['discharge2_counter_Ah']/groups[v['cell']][0]['discharge2_counter_Ah'])
                           for v in visits.values() if v['good_mat'] and v['name'] not in {r['record'] for r in links}},
        gap_control={k:rate(visits,k if k!='all' else None) for k in ('all','state4','gap')})


def render():
    visits=inputs()
    groups=by_cell(visits.values())
    links=list(join(visits))
    cells=[]
    for c,g in groups.items():
        for cut in ('all','pass','state4','gap'):
            a,b,d=means(g,'counter',cut)
            seq=[r for r in g if cut not in ('state4','gap') or not r[cut]]
            e=seq[-1]
            cells.append(dict(cell=c,TP=e['tp'],good_mat=int(e['good_mat']),cut=cut,visits=len(seq),
                         CE1_pct=a,CE2_pct=b,both_pct=d,last=e['name'],
                         CC2_pct=100*e['cc2']/g[0]['cc2'],
                         CCCV2_pct=100*e['discharge2_counter_Ah']/g[0]['discharge2_counter_Ah']))
    for name,rows in [('links',links),('cells',cells),('ranks',ranking(groups))]:
        f=io.StringIO()
        writer=csv.DictWriter(f,rows[0].keys(),lineterminator='\n')
        writer.writeheader()
        for r in rows:
            writer.writerow({k:round(v,7) if isinstance(v,float) else v for k,v in r.items()})
        yield 'impact_'+name+'.csv',f.getvalue()
    yield 'impact.json',json.dumps(describe(visits,links),sort_keys=True,indent=2,
               allow_nan=False)+'\n'


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--save',action='store_true')
    args=p.parse_args()
    for filename,s in render():
        path=HERE/filename
        if args.save:
            path.write_text(s)
        elif s!=path.read_text():
            raise ValueError(filename)
        if filename.endswith('json'):
            print(s)
