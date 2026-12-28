"""Point and translation symmetries of the specified nonmagnetic model.

Use integer fractional coordinates. Only reductions for the CHGNet tests,
which do not take sublattice spin labels as inputs.
"""
from functools import lru_cache
from itertools import product
from math import dist

from crystal import expand, lattice, vector, distance
from network import all_sites
from relax import CANDIDATES


@lru_cache(None)
def group(size=2, w=True):
    atoms=expand(size)
    unit=10000
    mod=unit*size
    idx={(s.site,*(round(t*mod) for t in s.frac)):s.index for s in atoms}
    if len(idx)!=len(atoms):
        raise ValueError('duplicate sites')
    operations=set()
    for sx,sy in product((1,-1),repeat=2):
        for a,b,c in product(range(size),repeat=3):
            image=[0]*(len(atoms)+1)
            for (name,x,y,z),k in idx.items():
                target=(name,(sx*x+((sx-sy)//2)*y+a*unit)%mod,
                        (sy*y+b*unit)%mod,(sx*z+c*unit)%mod)
                image[k]=idx[target]
            if sorted(image)!=list(range(len(atoms)+1)):
                raise ValueError('permutation')
            if not w or image[1]==1:
                operations.add(tuple(image))
    if len(operations)!=(2 if w else 4*size**3):
        raise ValueError('symmetry count')
    return tuple(sorted(operations))


@lru_cache(None)
def orbit(pair,w=True):
    return tuple(sorted({tuple(sorted(t[i] for i in pair)) for t in group(w=w)}))


def representative(pair,w=True):
    return orbit(pair,w)[0]


def classes(w=True):
    return [p for p in all_sites() if p==representative(p,w)]


def known(w):
    ids={}
    for name,p in CANDIDATES.items():
        ids.setdefault(representative(p,w),name)
    return ids


def shell():
    atoms=expand()
    return frozenset(t.index for t in atoms
                     if t.element=='Li' and distance(atoms[0],t)<3.)


def tag(pair):
    return 'v'+'-'.join(map(str,pair))


def summary():
    for w in [False,True]:
        for n in (0,1,2):
            l=[p for p in classes(w) if len(p)==n]
            todo=[p for p in l if p not in known(w)]
            print('W' if w else 'host',n,len(l),len(todo),
                  sum(len(orbit(p,w)) for p in l))


if __name__=='__main__':
    summary()
