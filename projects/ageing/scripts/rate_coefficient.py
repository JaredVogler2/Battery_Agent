"""A59. Temperature coefficient magnitudes before and after the exploratory jump screen."""
from collections import defaultdict
from math import inf
import sys

from cycling_energy import artifact
from shared_rate import batches, program
from visit_influence import CAP, SCALE
from voltage import table

SIGNS = ('positive','negative')
LIMITS = (1,5,10)


def minimum(intervals):
    """Find the smallest permitted |gamma| (mV/K) and a visit setting the bound."""
    if not intervals or any(x is None for x in intervals.values()):
        return inf,''
    lo = max(x[0] for x in intervals.values())
    visit = min(intervals,key=lambda k:intervals[k][1])
    hi = intervals[visit][1]
    if abs(hi-lo)<1e-7:
        raise ValueError('inspect close intersection')
    if hi<lo:
        return inf,''
    return 1000*(1-hi)/(SCALE*hi),visit


def verify(batch,sign,expected):
    # Re-optimize y across all visits without the compact transformation.
    lp = program(batch,1 if sign=='positive' else -1,'combined')
    lp.variables[1] = (CAP,CAP)
    fit = lp.extreme(-1)
    if fit.status==2 and expected==inf:
        return
    if fit.status==3 and expected==0:
        return
    if (not fit.success or min(fit.slack)<-1e-7 or fit.x[0]<=0
            or abs(expected-1000/fit.x[0])>1e-5):
        raise ValueError((batch[0][0],sign,expected,fit.message))


def analyze():
    jumps = defaultdict(list)
    for row in table('shared_jumps'):
        jumps[row['cohort'],row['cell'],row['cycle']].append(int(row['gt2']))
    values = {}
    for r in table('shared_projection'):
        if r['mode']=='combined':
            key = r['cohort'],r['cell'],r['sign'],r['cycle']
            values[key] = None if r['empty']=='True' else (float(r['r_lower']),float(r['r_upper']))
    for name,cell,batch in batches():
        cohort = 'primary' if name=='compact' else name
        records = {v[0]:jumps[cohort,cell,v[0]] for v in batch}
        if any(len(q)!=3 for q in records.values()):
            raise ValueError('incomplete temperature audit')
        for screen in (False,True):
            selected = [v for v in batch if not screen or not any(records[v[0]])]
            per_visit = {v[0]:inf for v in selected}
            common = []
            for sign in SIGNS:
                intervals = {v[0]:values[name,cell,sign,v[0]] for v in selected}
                bound,k = minimum(intervals)
                verify(selected,sign,bound)
                common.append((bound,sign,k))
                for key,val in intervals.items():
                    per_visit[key] = min(per_visit[key],minimum({key:val})[0])
            bound,branch,visit = min(common)
            if any(abs(v-limit)<1e-5 for v in per_visit.values() for limit in LIMITS):
                raise ValueError('inspect close magnitude')
            peak = max(per_visit,key=per_visit.get)
            yield dict(cohort=name,cell=cell,screen=screen,visits=len(selected),
                       omitted='|'.join(k for k in records if k not in per_visit),
                       common_mV_K=round(bound,5) if bound<inf else '',
                       sign=branch if bound<inf else 'empty',limiting_cycle=visit,
                       individual_max_mV_K=round(per_visit[peak],5),individual_cycle=peak,
                       **{f'fail_{limit}mV_K':sum(v>limit for v in per_visit.values())
                          for limit in LIMITS})


if __name__=='__main__':
    rows = list(analyze())
    artifact('coefficient',rows,'--write' in sys.argv,'shared')
    print('Checked',len(rows),'coefficient comparisons at ±0.5 °C.')
