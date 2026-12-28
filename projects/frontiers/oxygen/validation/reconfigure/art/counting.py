"""Voltage-ratio obstruction and physical device counts for the topology study."""
from fractions import Fraction as F
from functools import reduce
from itertools import pairwise
from math import gcd
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from routing import STATES, WEIGHTS, LIGHT, balanced, matrix


def headroom(g, jump=2):
    """At fixed positive V per cell, after / before = jump."""
    lo, hi = 48+F(g), 70-F(g)
    if hi < lo or lo<=0 or jump < 1:
        raise ValueError('bad reserve or multiplier')
    excess = max(F(0), jump*lo-hi)
    return hi/lo, excess, excess/(jump*lo)


def count():
    yield ['cells', 'series', 'largest_jump', 'greatest_uniform_module_cells',
           'permanent_groups', 'basis', 'numerator','denominator','devices','units',
           'ratio','under_three','extra_devices_to_three']
    for n, z in STATES.items():
        cuts, paths = matrix(n)
        m = len(cuts)+1
        assert set(cuts) == {j for s in z for j in range(s,n,s)}
        largest = max(F(v,u) for u,v in pairwise(z))
        g = reduce(gcd,z)
        for mode, weights, poles in [('light',LIGHT,2), ('reference',WEIGHTS,2),
                                     ('double',WEIGHTS,4), ('oneway',WEIGHTS,1)]:
            _, w = balanced(n,weights)
            for top, a in [('banks',len(w)), ('packages',poles*sum(w))]:
                for bottom, b in [('cells',n), ('largest_uniform_modules',n//g),
                                  ('permanent_groups',m)]:
                    yield [n,' '.join(map(str,z)),str(largest),g,m,mode,top,bottom,a,b,
                           str(F(a,b)),int(a<3*b),max(0,3*b-a)]


if __name__=='__main__':
    import argparse
    from review import verify
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--write', action='store_true')
    verify(HERE,'counts.csv',count(),p.parse_args().write)
    for guard in (0,1):
        print(guard,headroom(guard))
