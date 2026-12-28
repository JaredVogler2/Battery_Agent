"""Observed timing envelope, prospective stress blocks and deadline accounting."""
import argparse
from fractions import Fraction as F
from itertools import product
from math import ceil

from deadline import check_last,latest_group
from records import save,check
from timing import read,difference,PROCESSING,VIRTUAL,PLAN,stream


def reserve(w,grid=60):
    return tuple(grid*ceil((v+PROCESSING+w)/grid) for v in VIRTUAL)


def offsets(gaps):
    return (0,0,gaps[0],sum(gaps[:2]),sum(gaps))


def cost(design,gaps,width):
    origins=offsets(gaps)
    tail=max(t+a for t,a in zip(latest_group(),origins[1:]))
    # Relative to the first actual origin, using the worst possible
    # spread of clock deviations. Allow time for processing after receipt.
    verdict=sum(gaps)+width+check_last()+PROCESSING
    return [design,float(width),*gaps,sum(gaps),float(sum(gaps)+width),ceil(verdict),
            ceil(tail+width),ceil(tail+width+PROCESSING-verdict)]


def costs():
    yield ['case','cutoff_error_range_s','gap1_s','gap2_s','gap3_s','planned_span_s',
           'max_observed_span_s','outer_decision_s','outer_all_reports_s',
           'difference_without_processing_s']
    t=[F(r['duration_s']) for r in read('times')]
    yield cost('exact_minute',PLAN,F(120))
    for description,values in (('observed',t),('previous',difference(t))):
        w=max(values)-min(values)
        for tick in (1,60):
            p=reserve(w,tick)
            for corner in product((0,w),repeat=5):
                actual=sorted(x+e for x,e in zip(offsets(p),corner))
                check(len(stream(actual))==5,'gap failure')
            yield cost(description+'_'+str(tick),p,w)


def split():
    """Chronological check, fit only to the first 10 discharges."""
    t=[F(r['duration_s']) for r in read('times')]
    yield ['type','first10_error_range_s','fitted_plan_s','cycles_11to20_in_range',
           'test_groups','sufficient','worst_reserve_s','first_uncovered_cycle']
    for name,training,test in [('unchanged',t[:10],t[10:]),
                               ('previous',difference(t[:10]),difference(t[9:]))]:
        lo,hi=min(training),max(training)
        p=reserve(hi-lo)
        covered=[lo<=a<=hi for a in test]
        blocks=[]
        for j in range(len(test)-4):
            origin=sorted(o+e for o,e in zip(offsets(p),test[j:j+5]))
            spare=min(a-b-v-PROCESSING for a,b,v in zip(origin[2:],origin[1:],VIRTUAL))
            check((spare>=0)==(len(stream(origin))==5),'not equivalent')
            blocks.append(spare)
        yield [name,float(hi-lo),sum(p),sum(covered),len(blocks),sum(x>=0 for x in blocks),
               float(min(blocks)),next((i+11 for i,x in enumerate(covered) if not x),'')]


def run(write=False):
    save('costs',costs(),write)
    save('chronology',split(),write)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--write',action='store_true')
    run(p.parse_args().write)
