"""M07–08. Fixed-mass checks and bounds on sparse electrode energy measurements."""
import argparse
from decimal import Decimal as D, localcontext
from itertools import pairwise, product
from pathlib import Path

from sodium_comparison import sheet, COLUMNS, artifact


PANELS = {
    'NFM': (15, 'U V W X Y Z AA', 'AB AC AE AF'),
    'NVP': (10, 'AH AI AJ AK AL AM AN', 'AO AP AQ AR'),
    'NMT': (10, 'AS AT AU AV AW AX AY', 'AZ BA BB BC'),
}
CHECKS = (1,4,20,50,100)
EXTRA = 'AH AI AJ AK AL AM AN AO AP AQ AR AS AT AU AV AW AX AY AZ BA BB BC'.split()
HALF_CENT = D('.005')


def read(cols, panel):
    """Energy triples in control, NFO excluded and NFO included order."""
    _, summary, cycling = PANELS[panel]
    lab0,q0,w0,lab1,q1,we,wi = summary.split()
    j0,v0,j1,v1 = cycling.split()
    for i,j in ((lab0,lab1),(j0,j1)):
        if (cols[i][2],cols[j][2]) != ('Without NFO','With NFO'):
            raise ValueError('arms reversed')
    if 'base total mass' not in cols[wi][3]:
        raise ValueError('energy convention changed')
    capacity = [{n:cols[v][n+3] for n in range(1,101)} for v in (v0,v1)]
    if any(cols[j][n+3] != n for j in (j0,j1) for n in capacity[0]):
        raise ValueError('cycle index')
    energy, details = {}, []
    for k,n in enumerate(CHECKS,4):
        expected = '0.1C' if n==1 else 'Cyc.'+str(n)
        if {cols[lab0][k],cols[lab1][k]} != {expected}:
            raise ValueError('checkpoint label')
        a,b,c = energy[n] = tuple(cols[w][k] for w in (w0,we,wi))
        u,v = capacity[0][n],capacity[1][n]
        if min(a,c,u,v)<=0 or b<=c:
            raise ValueError('nonpositive or inverted data')
        dx,dy = cols[q0][k]-u,cols[q1][k]-v
        details.append(dict(host=panel, cycle=n, control_bar_minus_series_mAh_g=dx,
                            NFO_bar_minus_series_mAh_g=dy, NFO_over_base_mass=b/c-1,
                            gain_pct=100*(c/a-1), gain_excluding_pct=100*(b/a-1),
                            control_factor=a/u, included_factor=c/v, excluded_factor=b/v))
    return capacity,energy,details


def mass_interval(pairs, allowance):
    """Intersection of mass ratios M_additive/M_both_excluding_additive."""
    if allowance<0 or not pairs or any(min(x,y)<=allowance for x,y in pairs):
        raise ValueError('invalid energy intervals')
    lo = max((x-allowance)/(y+allowance)-1 for x,y in pairs)
    hi = min((x+allowance)/(y-allowance)-1 for x,y in pairs)
    if hi<max(0,lo):
        raise ValueError('no common mass ratio')
    return max(D(0),lo),hi


def minimum_allowance(pairs):
    """Largest pairwise lower-vs-upper crossover for x>y>0."""
    if not pairs or any(x<=y or y<=0 for x,y in pairs):
        raise ValueError('expected a positive mass penalty')
    return max((x*v-u*y)/(x+y+u+v) for (x,y),(u,v) in product(pairs,repeat=2))


def closure(panel, energy):
    pairs = [(u,v) for _,u,v in energy.values()]
    dose = D(PANELS[panel][0])/100
    lo,hi = mass_interval(pairs,HALF_CENT)
    return dict(host=panel, min_allowance_Wh_kg=minimum_allowance(pairs),
                ratio_lo=lo, ratio_hi=hi, fraction_all_lo=lo/(1+lo),
                fraction_all_hi=hi/(1+hi), inferred_anode_to_base_cathode_lo=dose/hi-1,
                inferred_anode_to_base_cathode_hi=dose/lo-1)


def parts(capacity, energy, upper, dc=D(0), de=D(0)):
    """Return checkpoint work and missing-cycle contribution at zero excursion.

    To minimize, lower all energies, increase capacities at the checkpoints,
    decrease capacities elsewhere, and use the lower neighboring factor.
    """
    anchors = sorted(energy)
    if (len(anchors)<2 or min(dc,de)<0 or min(energy.values())<=de or
            any(capacity[i]<=dc for i in range(anchors[0],anchors[-1]+1))):
        raise ValueError('invalid anchor or uncertainty')
    sign = 1 if upper else -1
    choose = max if upper else min
    direct = sum(energy[i]+sign*de for i in anchors)
    factor = {i:(energy[i]+sign*de)/(capacity[i]-sign*dc) for i in anchors}
    missing = D(0)
    for a,b in pairwise(anchors):
        total = sum(capacity[i]+sign*dc for i in range(a+1,b))
        missing += total*choose(factor[a],factor[b])
    return direct,missing


def cumulative(panel, capacity, energy, include, dc, de):
    # Formation is outside the common cycle-4 to cycle-100 horizon.
    arms = [{n:w[j] for n,w in energy.items() if n>=4}
            for j in (0,2 if include else 1)]
    ends = [[parts(q,w,upper,dc,de) for upper in (False,True)]
            for q,w in zip(capacity,arms)]
    (lc,hc),(lt,ht) = ends
    spare = sum(lt)-sum(hc)
    slope = lt[1]+hc[1]
    if not 0<spare<slope:
        raise ValueError('cannot bracket zero between zero and unit excursion')
    return dict(host=panel, count_NFO=include, capacity_allowance_mAh_g=dc,
                energy_allowance_Wh_kg=de, control_low_Wh_kg=sum(lc),
                control_high_Wh_kg=sum(hc), treated_low_Wh_kg=sum(lt),
                treated_high_Wh_kg=sum(ht), gain_low_pct=100*spare/sum(hc),
                gain_high_pct=100*(sum(ht)/sum(lc)-1), margin_Wh_kg=spare,
                sensitivity_Wh_kg=slope, excursion_to_tie_pct=100*spare/slope,
                margin_at_10pct_Wh_kg=spare-slope/10)


def run(source, write=False):
    cols = sheet(source,COLUMNS+EXTRA)
    anchors,ratios,outcomes = [],[],[]
    with localcontext() as ctx:
        ctx.prec = 40
        for panel in PANELS:
            capacity,energy,detail = read(cols,panel)
            anchors.extend(detail)
            ratios.append(closure(panel,energy))
            for include in (True,False):
                for dc,de in ((D(0),D(0)),(D('.05'),HALF_CENT)):
                    outcomes.append(cumulative(panel,capacity,energy,include,dc,de))
        for name, data in [('anchors',anchors),('mass',ratios),('totals',outcomes)]:
            artifact('energy_'+name,data,write)
    print('Verified 15 energy checkpoints, 3 mass intersections and 12 throughput bounds.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',type=Path,required=True,help='Wu et al. Data S1 ZIP')
    parser.add_argument('--write',action='store_true')
    args = parser.parse_args()
    run(args.source,args.write)
