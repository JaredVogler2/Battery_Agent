"""Resume all remaining 2x2x2 local optimizations after running relax.py.

Jobs within a model can be split with --parts n --part i. No network access.
"""
import argparse
import csv
from math import isfinite
from pathlib import Path

from network import WEIGHTS, FILES, load, HERE
from orbit import classes, known, tag, shell
from relax import CANDIDATES, evaluate, stem


def queue(key):
    sites=shell()
    with (HERE/FILES[key]).open() as f:
        starts={tuple(int(r[k]) for k in ('Li_1','Li_2') if int(r[k])):
                float(r['W_eV']) for r in csv.DictReader(f)}

    def order(p):
        if len(p)==1:
            return (0,p[0])
        if set(p)<=sites:
            return (1,starts[p])
        return (2,starts[p])

    # Resolve host classes, single vacancies, first-shell and lowest fixed
    # outsiders before the remaining candidates. Every orbit is included.
    for w in [False,True]:
        done=known(w)
        for pair in sorted((p for p in classes(w) if p not in done),key=order):
            yield w,pair


def runner(key,dest,part=0,parts=1,start=0,stop=None,reverse=False):
    if not 0<=part<parts:
        raise ValueError('job split')
    jobs=list(queue(key))[start:stop][part::parts]
    if reverse:
        jobs.reverse()
    print(key,'jobs',len(jobs),'split',part,'of',parts,flush=True)
    model=None
    for w,pair in jobs:
        name=tag(pair)
        out=dest/stem(key,name,w,2)
        if out.with_suffix('.xyz').exists():
            with out.with_suffix('.csv').open() as f:
                v=list(csv.DictReader(f))[-1]
            if float(v['fmax_eV_A'])<=.03 and isfinite(float(v['eV'])):
                continue
            raise ValueError('check unconverged job',out)
        if model is None:
            model=load(key)
        CANDIDATES[name]=pair
        evaluate(model,name,w,2,out)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('dest',type=Path)
    p.add_argument('--model',choices=WEIGHTS,required=True)
    p.add_argument('--part',type=int,default=0)
    p.add_argument('--parts',type=int,default=1)
    p.add_argument('--start',type=int,default=0,help='zero-based inclusive queue index')
    p.add_argument('--stop',type=int,help='exclusive queue index, before partitioning')
    p.add_argument('--reverse',action='store_true')
    a=p.parse_args()
    a.dest.mkdir(exist_ok=True,parents=True)
    runner(a.model,a.dest,a.part,a.parts,a.start,a.stop,a.reverse)
