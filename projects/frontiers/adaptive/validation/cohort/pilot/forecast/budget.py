"""Finite budget table, timing stress, and training-range obstruction."""
import argparse
from fractions import Fraction as F
from statistics import median,mean

from archive import T, curves, save, records
import coin
from sparse import Game


def budgets(a,compact=False):
    yield ['clock','point_mV','earliest_slot_s','deadline','fixed','adaptive',
           'one_fixed_schedule_s','latest_adaptive_start_s','disjoint_pairs']
    for mode in ('index','grid'):
        for e in ((20,) if compact else (10,20,24,25)):
            for start,common in ((0,False),(60,True),(0,True)):
                if common and e!=20 and start==0:
                    continue
                g=Game(a,mode,e,start=start*T,common=common)
                fixed=g.fixed()
                depth=g.adaptive()
                if fixed is None:
                    impossible=next(p for p,z in g.ok.items() if not z)
                    detail=['none','none','','','blocked '+'-'.join(map(str,impossible))]
                else:
                    nodes=list(g.paths(g.ids,depth))
                    records.check(all(k is None or k<=min(g.deadline[i] for i in ids)
                                      for ids,m,k,children in nodes),'late decision')
                    detail=[len(fixed),depth,' '.join(str(k*30) for k in fixed),
                            30*g.latest(g.ids,depth),
                            ' '.join(f'{i}-{j}' for i,j in g.independent_pairs())]
                yield [mode,e/10,start,'common' if common else 'individual',*detail]


def drift():
    yield ['series','train','held','train_lo_s','train_hi_s','later_lo_s','later_hi_s',
           'nearest_interval_over_60','control','within_60','MAE_s','worst_s']
    data={'pouch':[F(s[-1][0],T) for s in curves().values()]}
    for es,z in coin.load().items():
        data[f'coin{es}']=[F(s[-1][0],coin.U) for s in z.values()]
    for name,d in data.items():
        cut=len(d)//2
        train,held=d[:cut],d[cut:]
        lower=[max(0,min(train)-x,x-max(train)) for x in held]
        tests={'range_distance_oracle':lower}
        for count in (0,1,3,5):
            label='previous' if not count else 'median_last_'+str(count)+'_differences'
            tests[label]=[]
            for j in range(cut,len(d)):
                shift=median(d[k]-d[k-1] for k in range(j-count,j)) if count else F(0)
                tests[label].append(abs(d[j]-d[j-1]-shift))
        for key,errors in tests.items():
            values=[min(train),max(train),min(held),max(held)]
            yield [name,cut,len(held),*(f'{float(x):.6f}' for x in values),
                   sum(x>60 for x in lower),key,sum(x<=60 for x in errors),
                   f'{float(mean(errors)):.6f}',f'{float(max(errors)):.6f}']


def run(write=False):
    save('drift',drift(),write)
    save('budgets',budgets(curves()),write)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--write',action='store_true')
    run(p.parse_args().write)
