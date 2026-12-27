"""A14. Post hoc comparison holding the scored calendar visits fixed."""
from collections import defaultdict
from statistics import mean
import sys

from cycling_energy import artifact, metrics
from sequence import score
from voltage import table


def analyze():
    inputs = table('voltage_inputs') + table('sequence_inputs')
    last = {r['cell'] for r in inputs if r['visit']=='9'}
    predictions = [r for r in score(inputs, False) if r['visit']<=8]
    ref = {(r['cell'],int(r['visit'])):float(r['ref_Wh']) for r in table('follow_up_references')}
    metadata = {(r['cell'],int(r['visit'])):r for r in inputs}
    first_five = [dict(r, record=metadata[r['cell'],r['visit']]['record']) for r in predictions if r['visit']<=6]
    by_cell = defaultdict(list)
    for r in first_five:
        by_cell[r['cell']].append(r)
    if len(last)!=22 or len(by_cell)!=24 or any(len(v)!=5 for v in by_cell.values()):
        raise ValueError('unmatched visits')
    for cell, records in sorted(by_cell.items()):
        own = records[0]
        mates = [r for r in first_five if r['cell']!=cell and r['cell'] in last and
                 r['storage']==own['storage'] and r['suffix']==own['suffix']]
        stats = metrics(records,'lookup')[0]
        def change(c):
            return 100*(ref[c,6]/ref[c,1]-1)
        yield dict(cell=cell, storage=own['storage'], suffix=own['suffix'], ninth=cell in last,
                   reference_1_Wh=ref[cell,1], reference_6_Wh=ref[cell,6],
                   reference_change_pct=change(cell),
                   matched_change_pct=mean(change(r['cell']) for r in mates) if mates else None,
                   channels=len({metadata[cell,r['visit']]['channel'] for r in records}),
                   mean_Wh=mean(r['actual'] for r in records), mae_Wh=stats['mae_Wh'],
                   bias_Wh=stats['bias_Wh'], max_over_Wh=stats['max_over_Wh'],
                   above_025=stats['above_025'], matched_ninth_cells=len(mates)//5,
                   matched_ninth_mae_Wh=metrics(mates,'lookup')[0]['mae_Wh'] if mates else None)


def comparison():
    inputs = table('voltage_inputs') + table('sequence_inputs')
    last = {r['cell'] for r in inputs if r['visit']=='9'}
    for filtered in (False,True):
        files = {(r['cell'],int(r['visit'])):r['record'] for r in inputs}
        rows = [dict(r,record=files[r['cell'],r['visit']]) for r in score(inputs,filtered)]
        for stop in (6,8):
            for group in ('all','ninth','missing'):
                for temp in ('all','45'):
                    keep = [r for r in rows if r['visit']<=stop and
                            (temp=='all' or temp==r['storage']) and
                            (group=='all' or (r['cell'] in last)==(group=='ninth'))]
                    for model in ('lookup','previous','assignment','linear'):
                        stats = metrics(keep,model)[0]
                        yield dict(filtered=filtered, last_visit=stop, follow_up=group, storage=temp,
                                   model=model, **stats)


def run(write=False):
    artifact('cells', list(analyze()), write, 'follow_up')
    artifact('summary', list(comparison()), write, 'follow_up')


if __name__=='__main__':
    run('--write' in sys.argv)
