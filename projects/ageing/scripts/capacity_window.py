"""A38. Compare average voltage with voltage over equal delivered charge."""
import sys
from capacity_pairs import inventory, measured, histories, splits
from cycling_energy import artifact
from capacity_extract import GAIN_PCT
from voltage import table


def decompose(old,new):
    q0,w0,q,w = (float(r['integral_'+k]) for r in (old,new) for k in ('Ah','Wh'))
    common = float(new['common_Ah'])
    c0,c = float(new['common_initial_Wh']),float(new['common_now_Wh'])
    if not (0<common==min(q0,q) and 0<c0<=w0 and 0<c<=w):
        raise ValueError('invalid overlap')
    full = 1000*(w/q-w0/q0)
    shared = 1000*(c-c0)/common
    def tail(energy,charge,prefix):
        if charge==common:
            if abs(energy-prefix)>1e-9:
                raise ValueError('missing prefix')
            return 0.
        return (1-common/charge)*(prefix/common-(energy-prefix)/(charge-common))
    composition = 1000*(tail(w0,q0,c0)-tail(w,q,c))
    if abs(full-shared-composition)>1e-7:
        raise ValueError('truncation identity')
    # Sign guaranteed for every voltage perturbation within ±e mV per trace,
    # with fixed passed charge. Opposite constant offsets attain each extreme.
    margin = min(full,-shared)/2
    return dict(common_Ah=common,delta_Ah=q-q0,full_mV=full,common_mV=shared,
                truncation_mV=composition,margin_mV=margin)


def cases(pairs):
    data = [measured(r,'integral') for r in pairs.values() if r['clean']]
    for visits in histories(data):
        base = pairs[visits[0]['record']]
        for r in visits[1:]:
            for arm in ('a','b'):
                yield dict(cell=r['cell'],cycle=r['cycle'],record=r['record'],arm=arm,
                           **decompose(base[arm],pairs[r['record']][arm]))


def scores(data):
    for name,block in splits(data):
        rows = sum(block.values(),[])
        grouped = {}
        for r in rows:
            grouped.setdefault(r['record'],[]).append(r['margin_mV'])
        if any(len(v)!=2 for v in grouped.values()):
            raise ValueError('incomplete pair')
        hit = max(grouped,key=lambda k:min(grouped[k]))
        for e in (0,.5,1,2,5):
            yield dict(cell=name,allowance_mV=e,visits=len(grouped),traces=len(rows),
                       shorter=sum(r['delta_Ah']<0 for r in rows),
                       mean_up=sum(r['full_mV']>2*e for r in rows),
                       common_down=sum(r['common_mV']<-2*e for r in rows),
                       reversal=sum(r['margin_mV']>e for r in rows),
                       both=sum(min(v)>e for v in grouped.values()),
                       either=sum(max(v)>e for v in grouped.values()),
                       largest_min_margin_mV=min(grouped[hit]),record=hit)


def robustness(data, pairs, align):
    keys = {(r['record'],r['arm'],float(r['gain_pct'])):r for r in align}
    for pct in GAIN_PCT:
        adjusted = []
        for r in data:
            entry = keys[r['record'],r['arm'],pct]
            new = pairs[r['record']][r['arm']]
            v = float(new['integral_Wh'])/float(new['integral_Ah'])
            diff = (1000*(float(entry['min_initial_V'])-v)
                    if entry['always_shorter']=='True' else 0.)
            margin = min(r['full_mV'],diff)/2
            if (abs(margin-r['margin_mV'])>1e-5 and pct==0) or margin>max(0,r['margin_mV'])+1e-5:
                raise ValueError('uncertainty inconsistency')
            adjusted.append(dict(r,margin_mV=margin))
        for name,block in splits(adjusted):
            group = sum(block.values(),[])
            for e in (0,1,5):
                marks = {}
                for r in group:
                    marks.setdefault(r['record'],[]).append(r['margin_mV']>e)
                yield dict(cell=name,gain_pct=pct,mV=e,visits=len(marks),traces=len(group),
                           reversal=sum(sum(v) for v in marks.values()),
                           both=sum(all(v) for v in marks.values()),either=sum(any(v) for v in marks.values()))


def run(write=False):
    pairs = {r['record']:r for r in inventory()}
    rows = list(cases(pairs))
    robust = list(robustness(rows,pairs,table('a123_capacity_alignment')))
    artifact('window_robustness',robust,write,'a123_capacity')
    artifact('window_cases',rows,write,'a123_capacity')
    artifact('window_summary',list(scores(rows)),write,'a123_capacity')
    print('Checked',len(rows),'matched charge windows.')


if __name__=='__main__':
    run('--write' in sys.argv)
