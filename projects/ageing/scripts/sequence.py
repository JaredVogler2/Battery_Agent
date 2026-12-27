"""Assess a fixed voltage table at intermediate visits. Aggregate within cell first."""
from collections import defaultdict
from pathlib import Path
from statistics import mean
import sys
from audit import save
from voltage import MODELS, estimate, raw, table

VISITS = tuple(f'{n:02}' for n in range(2,9))
ALL_MODELS = (*MODELS, 'previous', 'minus_5mV', 'plus_5mV')


def valid(row, filtered):
    return not row['excluded'] and (not filtered or 15 <= float(row['discharge_C']) <= 35)


def score(rows, filtered):
    index = {(r['cell'],int(r['visit'])):r for r in rows}
    if len(index)!=len(rows):
        raise ValueError('duplicate cell and visit')
    first = [r for r in rows if r['visit']=='1' and valid(r,filtered)]
    for (cell, visit), r in sorted(index.items()):
        if visit==1 or not valid(r,filtered):
            continue
        own, previous = index[cell,1], index.get((cell,visit-1))
        if previous is None and visit!=9:
            raise ValueError('missing previous visit')
        train = [t for t in first if t['cell']!=cell]
        if (len(train)<20 or max(t['start'] for t in first)>=r['start']
                or (previous and previous['start']>=r['start'])):
            raise ValueError('insufficient or unordered history')
        if (own['suffix'],own['storage'])!=(r['suffix'],r['storage']):
            raise ValueError('inconsistent storage condition')
        def carry(source):
            return float(source['arrival_Wh']) if source and valid(source,filtered) else None
        def shifted(mV):
            return estimate(train,dict(r,last_V=float(r['last_V'])+mV/1000))['lookup']
        yield dict(scenario='filtered' if filtered else 'all', cell=cell, visit=visit,
                   storage=r['storage'], suffix=r['suffix'], actual=float(r['arrival_Wh']),
                   n_train=len(train), **estimate(train,r), own_first=carry(own),
                   previous=carry(previous), minus_5mV=shifted(-5), plus_5mV=shifted(5))


def errors(rows, model):
    by_cell = defaultdict(list)
    for r in rows:
        if r[model] is not None:
            by_cell[r['cell']].append(r[model]-r['actual'])
    return by_cell


def summarize(rows, scenario, visits, storage):
    for model in ALL_MODELS:
        subset = [r for r in rows if r[model] is not None]
        if not subset:
            continue
        values = errors(subset,model)
        lookup = errors(subset,'lookup')
        cells = list(values)
        mae = [mean(map(abs,values[c])) for c in cells]
        matched = [mean(map(abs,lookup[c])) for c in cells]
        e = [v for vs in values.values() for v in vs]
        yield dict(scenario=scenario, visits=visits, storage=storage, model=model,
                   records=len(e), cells=len(cells), mae_Wh=mean(mae),
                   bias_Wh=mean(mean(vs) for vs in values.values()),
                   max_over_Wh=max(0,max(e)), max_abs_Wh=max(map(abs,e)),
                   clipped=sum(r['clipped'] for r in subset) if model=='lookup' else None,
                   matched_lookup_mae_Wh=mean(matched),
                   cells_lookup_better=sum(a<b for a,b in zip(matched,mae)))


def report(predictions):
    for scenario in ('all','filtered'):
        subset = [r for r in predictions if r['scenario']==scenario]
        primary = [r for r in subset if 2<=r['visit']<=8]
        if len(primary)<120 or len({r['cell'] for r in primary})<20 or {r['visit'] for r in primary}!=set(range(2,9)):
            raise ValueError('insufficient sequence coverage')
        for storage in ('all','25','45'):
            keep = [r for r in primary if storage=='all' or r['storage']==storage]
            yield from summarize(keep,scenario,'2-8',storage)
        for n in range(2,10):
            yield from summarize([r for r in subset if r['visit']==n],scenario,str(n),'all')


def decision(stats):
    summary = {r['model']:r for r in stats if r['scenario']=='all'
               and r['visits']=='2-8' and r['storage']=='all'}
    mae = summary['lookup']['mae_Wh']
    return dict(absolute=mae<.1, vs_linear=mae<=.8*summary['linear']['mae_Wh'],
                vs_assignment=mae<=.8*summary['assignment']['mae_Wh'],
                overestimate=summary['lookup']['max_over_Wh']<=.25)


def write(name, rows):
    save('sequence_'+name+'.csv',[{k:round(v,9) if isinstance(v,float) else v for k,v in row.items()}
                                   for row in rows])


def revisit():
    rows = table('voltage_inputs')
    results = []
    for filtered in (False,True):
        sample = list(score(rows,filtered))
        results.extend(summarize(sample,'filtered' if filtered else 'all','9','all'))
    write('ninth',results)


def main():
    sequence = table('sequence_inputs')
    if len(sequence)!=164:
        raise ValueError('incomplete visit inventory')
    rows = table('voltage_inputs')+sequence
    predictions = [r for filtered in (False,True) for r in score(rows,filtered)]
    stats = list(report(predictions))
    write('predictions',predictions)
    write('summary',stats)
    write('gate',[decision(stats)])


if __name__=='__main__':
    revisit()
    if '--ninth-only' not in sys.argv:
        if len(sys.argv)>1:
            write('inputs',raw(Path(sys.argv[1]),VISITS))
        main()
