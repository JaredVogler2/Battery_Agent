"""C56–57. Conditional tests of a size-only null using Li et al.'s rate data."""
import argparse
import csv
from fractions import Fraction as Q
from itertools import pairwise
from pathlib import Path
from io import StringIO

from channel_order import source, normalized, extreme

OUT = Path(__file__).resolve().parents[1] / 'results'
RATES = ('0.1','0.5','1','3','5','10','0.1_return')
CAP = Q(280)


def mean(xs):
    values = list(xs)
    return sum(values) / len(values)


def read(path):
    """Check the sheet layouts and labels, including conflicts with the main figure."""
    labels,a,b = source(path)  # Also pins the whole workbook by SHA-256.
    import openpyxl
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    try:
        h = list(wb['Supplementary Fig. 23'].values)
        main = list(wb['Figure 4'].values)
    finally:
        wb.close()
    if (len(h)!=72 or (h[0][0],h[0][12])!=('Supplementary Fig. 23a','Supplementary Fig. 23b')
            or main[0][8]!='Figure 4g' or main[0][14]!='Figure 4h'):
        raise ValueError('unexpected figure headers')
    groups = []
    for offset in (0,11):
        columns = []
        for j in range(5):
            k = offset+2*j
            if (h[1][k]!=f'Cell {j+1}-cycle number' or 'mAh' not in h[1][k+1]
                    or [r[k] for r in h[2:]]!=list(range(1,71))):
                raise ValueError('unexpected series layout')
            values = tuple(Q(str(r[k+1])) for r in h[2:])
            if min(values)<=0 or any((100*x)%1 for x in values):
                raise ValueError('capacity range or precision')
            columns.append(values)
        groups.append(columns)
    if any(len(set(group))!=5 for group in groups):
        raise ValueError('duplicated trajectory')
    checks = []
    for offset,name in [(8,'anisotropic'),(11,'isotropic')]:
        if (not main[1][offset].lower().startswith(name)
                or [r[offset] for r in main[2:] if r[offset] is not None]!=list(range(1,71))):
            raise ValueError('unexpected 4g labels')
        values = [Q(str(r[offset+1])) for r in main[2:72]]
        def discrepancy(series):
            return max(abs(x-y) for x,y in zip(series,values,strict=True))
        checks.append(dict(panel='4g',label=name,n=len(values),
                           max_vs_isotropic_1=discrepancy(groups[0][0]),
                           best_max_vs_anisotropic=min(map(discrepancy,groups[1])),
                           duplicated_points=''))
    for i,name in [(14,'anisotropic'),(18,'isotropic')]:
        if not (main[1][i].lower().startswith(name) and 'charge-' in main[1][i]
                and 'discharge-' in main[1][i+2]):
            raise ValueError('unexpected 4h labels')
        rows = [r for r in main[2:] if any(v is not None for v in r[i:i+4])]
        if any(None in r[i:i+4] for r in rows):
            raise ValueError('incomplete charge/discharge record')
        checks.append(dict(panel='4h',label=name,n=len(rows),
                           max_vs_isotropic_1='',best_max_vs_anisotropic='',
                           duplicated_points=sum(r[i:i+2]==r[i+2:i+4] for r in rows)))
    # Equal weight for each of five cells, retaining low and high steps per cell.
    blocks = [[[mean(c[i:i+10]) for c in cells] for cells in groups] for i in range(0,70,10)]
    return labels,a,b,blocks,checks


def prefixes(a,b,order):
    """Normalized threshold pairs. Order specifies which powder is smaller per bin."""
    if not len(a)==len(b)==len(order) or sum(a)!=1 or sum(b)!=1 or min(*a,*b)<0:
        raise ValueError('invalid histogram')
    x = y = Q(0)
    yield x,y
    for u,v,side in zip(a,b,order):
        if side=='B':
            yield x,y+v
        elif side=='A':
            yield x+u,y
        elif side!='=':
            raise ValueError('bad direction')
        x,y = x+u,y+v
        yield x,y


def hull(points):
    """Increasing upper boundary of normalized capacity pairs."""
    chain = []
    for x,y in sorted(set(points)):
        if chain and x==chain[-1][0]:
            chain.pop()
        while len(chain)>=2:
            (u,v),(w,z) = chain[-2:]
            if (y-z)*(w-u)<(z-v)*(x-w):
                break
            chain.pop()
        chain.append((x,y))
    if chain[0][0]!=0 or chain[-1]!=(1,1) or any(p[1]>q[1] for p,q in pairwise(chain)):
        raise ValueError('incomplete threshold set')
    return chain


def envelopes(a,b,kind):
    """Upper envelope for B given A, then upper envelope for A given B."""
    n = len(a)
    if kind=='free':
        return hull(prefixes(a,b,'B'*n)),hull(prefixes(b,a,'B'*n))
    if kind=='unordered':
        # The fractional knapsack solution for arbitrary bounded bin responses.
        def ranked(x,y):
            js = sorted(range(n),key=lambda j:(not x[j],y[j]/x[j] if x[j] else 0),reverse=True)
            return hull(prefixes([x[j] for j in js],[y[j] for j in js],'='*n))
        return ranked(a,b),ranked(b,a)
    order = '='*n if kind=='shared' else kind
    p = list(prefixes(a,b,order))
    return hull(p),hull([(y,x) for x,y in p])


def facets(chain):
    """Every edge gives y <= slope*x + intercept at unit ceiling."""
    for (x,y),(u,v) in pairwise(chain):
        m = (v-y)/(u-x)
        yield m,y-m*x


def ceiling(chain,x,cap=CAP):
    if not 0<=x<=cap:
        raise ValueError('outside capacity domain')
    return min(m*x+b*cap for m,b in facets(chain))


def vertical(chain,x,y,cap=CAP):
    """Smallest allowed upward pointwise difference when y exceeds the boundary."""
    if not 0<=x<=y<=cap:
        raise ValueError('expected 0 <= A <= B <= ceiling')
    result = max([Q(0)]+[(y-m*x-b*cap)/(1-b) for m,b in facets(chain) if b<1])
    if result>y-x or (result and result+ceiling(chain,x,cap-result)!=y):
        raise ArithmeticError('vertical witness')
    return result


def constraints(pair,chains,cap=CAP):
    """Half-planes u*c_A+v*c_B <= h on corrections to measured capacities."""
    x,y = pair
    yield x,0,cap
    yield 0,y,cap
    for slope,b in facets(chains[0]):
        yield -slope*x,y,b*cap
    for slope,b in facets(chains[1]):
        yield x,-slope*y,b*cap


def clip(poly,line):
    """Clip a convex polygon, retaining line or point intersections."""
    a,b,h = line
    def gap(p):
        return a*p[0]+b*p[1]-h
    out = []
    for u,v in zip(poly,poly[1:]+poly[:1]):
        p,q = gap(u),gap(v)
        if p<=0:
            out.append(u)
        if p*q<0:
            out.append(tuple(i+p*(j-i)/(p-q) for i,j in zip(u,v)))
    return out


def distance(p):
    return max(abs(v-1) for v in p)


def correction(pairs,chains,cap=CAP):
    """Minimax relative correction, with the (0,0) closure as fallback."""
    poly = [(Q(x),Q(y)) for x,y in ((0,0),(2,0),(2,2),(0,2))]
    for pair in pairs:
        for h in constraints(pair,chains,cap):
            poly = clip(poly,h)
    choices = [(Q(0),Q(0))]
    for a,b,h in ((1,-1,0),(1,1,2)):
        choices.extend(clip(poly,(a,b,h)))
    choices.extend(poly)
    if all(a+b<=h for pair in pairs for a,b,h in constraints(pair,chains,cap)):
        return Q(1),Q(1)
    p = min(choices,key=distance)
    if any(a*p[0]+b*p[1]>h for pair in pairs for a,b,h in constraints(pair,chains,cap)):
        raise ArithmeticError('correction violates hull')
    return p


def scenarios(a,b):
    for label,u,v in (('nominal',a,b),('rounded',extreme(a,False,False),extreme(b,True,False))):
        for rule in ('shared','free','unordered'):
            if rule=='unordered' and label!='nominal':
                continue
            chains = envelopes(normalized(u),normalized(v),rule)
            if label=='rounded':
                # Relax the common-histogram constraint by allowing the
                # opposite rounding direction for the reverse inequality.
                opposite = envelopes(normalized(extreme(a,True,False)),
                                     normalized(extreme(b,False,False)),rule)
                chains = chains[0],opposite[1]
            yield label,rule,chains


def control(blocks):
    for k in (0,6):
        x,y = [[u/v for u,v in zip(fast,slow)] for fast,slow in zip(blocks[5],blocks[k])]
        yield dict(reference=RATES[k],gap_pp=100*(mean(y)-mean(x)),
                   min_pair_gap_pp=100*(min(y)-max(x)),min_factor=min(y)/max(x),
                   max_pair_gap_pp=100*(max(y)-min(x)))


def per_pair(x,y,chains,cap):
    # Approach the nearer boundary from outside with opposite errors.
    if x>y:
        x,y,chains = y,x,chains[::-1]
    unit = offset = Q(0)
    for m,b in facets(chains[0]):
        deficit = y-m*x-b*cap
        unit = max(unit,deficit/(y+m*x))
        offset = max(offset,deficit/(1+m))
    if unit!=distance(correction([(x,y)],chains,cap)):
        raise ArithmeticError('gain program and direct formula disagree')
    if offset and ceiling(chains[0],x+offset,cap)!=y-offset:
        raise ArithmeticError('additive witness')
    return 100*unit,offset


def summary(a,b,blocks):
    rows = []
    for label,rule,chains in scenarios(a,b):
        chain = chains[0]
        for cap in (CAP,Q(320)):
            for i,(xs,ys) in enumerate(blocks):
                for estimand,x,y in [('mean',mean(xs),mean(ys)),('weakest',max(xs),min(ys))]:
                    upper = ceiling(chain,x,cap)
                    relative,absolute = per_pair(x,y,chains,cap)
                    row = dict(weights=label,diameters=rule,cap=cap,rate=RATES[i],comparison=estimand,
                               observed_gap=y-x,global_bound=cap*max(v-u for u,v in chain),
                               conditional_bound=upper-x,residual=y-upper,
                               correction_pct=relative,additive_correction=absolute)
                    rows.append(row)
    return rows


def joint(a,b,blocks):
    rows = []
    # The normalized weights are a legal witness even in the rounding box.
    for w in (a,b):
        if any(abs(v-20000*r)>1 for v,r in zip(w,normalized(w))):
            raise ValueError('nominal weights exceed rounding intervals')
    pairs = [(mean(x),mean(y)) for x,y in blocks]
    for label,rule,chains in scenarios(a,b):
        x,y = correction(pairs,chains)
        # Verify that one fixed placement suffices for all seven responses.
        # The split was identified after solving the nominal relaxation.
        witness = 'B'*52+'A'*(len(a)-52) if rule=='free' else rule
        fixed = envelopes(normalized(a),normalized(b),witness)
        p = correction(pairs,fixed)
        if distance(p)<distance((x,y)) or (label=='nominal' and distance(p)!=distance((x,y))):
            raise ArithmeticError('joint witness does not bracket optimum')
        rows.append(dict(weights=label,diameters=rule,lower_adjust_A=x,lower_adjust_B=y,
                         lower_pct=100*distance((x,y)),witness_adjust_A=p[0],witness_adjust_B=p[1],
                         upper_pct=100*distance(p)))
    return rows


def order_keys(labels,power,edges):
    """Squared horizontal coordinates without rates. Geometric edges as in C38."""
    d = [Q(str(k)) for k in labels]
    if any(not 0<u<v for u,v in pairwise(d)) or power not in (1,2):
        raise ValueError('diameter labels or exponent')
    if edges:
        z = [d[0]**3/d[1],*(u*v for u,v in pairwise(d)),d[-1]**3/d[-2]]
        return [v**power for v in z[1:]],[v**power for v in z[:-1]]
    z = [v**(2*power) for v in d]
    return z,z


def shifted_hull(keys,a,b,error):
    """Order by true rate times diameter to a power, pooling exact ties."""
    x,y = keys
    increments = {}
    for j,(position,mass,gain) in enumerate(((x,a,1+error),(y,b,1-error))):
        for z,t in zip(position,mass,strict=True):
            if t:
                increments.setdefault(z*gain**2,[Q(0),Q(0)])[j] += t
    p,r = zip(*(increments[k] for k in sorted(increments)))
    return hull(prefixes(p,r,'='*len(p)))


def coupled_limit(keys,a,b,pair,scale=10**7):
    x,y = pair
    def possible(s):
        chain = shifted_hull(keys,a,b,s)
        return (1-s)*y<=ceiling(chain,(1+s)*x)
    # At high enough corrections the target rates give equal corrected capacity.
    if possible(Q(0)):
        return Q(0),Q(0)
    l,h = 0,int(scale*(y-x)/(x+y))
    if x>=y or not possible(Q(h,scale)):
        raise ValueError('unable to bracket below equal corrected capacities')
    while h-l>1:
        m = (l+h)//2
        if possible(Q(m,scale)):
            h = m
        else:
            l = m
    return Q(l,scale),Q(h,scale)


def coupled(labels,a,b,blocks):
    xs,ys = blocks[5]
    for rounding in (False,True):
        p = normalized(extreme(a,False,False) if rounding else a)
        q = normalized(extreme(b,True,False) if rounding else b)
        for use_edges in (False,True):
            for power in (1,2):
                keys = order_keys(labels,power,use_edges)
                for name,pair in [('mean',(mean(xs),mean(ys))),('weakest',(max(xs),min(ys)))]:
                    l,h = coupled_limit(keys,p,q,pair)
                    yield dict(weights='rounded' if rounding else 'nominal',
                               diameters='edges' if use_edges else 'labels',power=power,
                               comparison=name,infeasible_pct=100*l,feasible_pct=100*h)


def sensitivity(a,b,blocks):
    xs,ys = blocks[5]
    for label,rule,chains in scenarios(a,b):
        for comp,x,y in [('mean',mean(xs),mean(ys)),('weakest',max(xs),min(ys))]:
            for pct in (0,1,5):
                s = Q(pct,100)
                gap = vertical(chains[0],(1+s)*x,(1-s)*y)
                yield dict(weights=label,diameters=rule,comparison=comp,
                           correction_pct=pct,rate_ratio=(1+s)/(1-s),
                           required_response_gap=gap)


def save(name,rows,write):
    rows = list(rows)
    buf = StringIO()
    out = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator='\n')
    out.writeheader()
    for row in rows:
        out.writerow({k:f'{float(v):.8f}' if isinstance(v,Q) else v for k,v in row.items()})
    path = OUT/f'facet_{name}.csv'
    if write:
        path.write_bytes(buf.getvalue().encode())
    elif buf.getvalue().encode()!=path.read_bytes():
        raise ValueError('stale '+name)
    print('Verified',len(rows),path.name)


def run(path,write=False):
    labels,a,b,blocks,checks = read(path)
    save('audit',checks,write)
    save('capacity',summary(a,b,blocks),write)
    save('correction',joint(a,b,blocks),write)
    save('retention',control(blocks),write)
    save('coupled',coupled(labels,a,b,blocks),write)
    save('sensitivity',sensitivity(a,b,blocks),write)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workbook',type=Path,required=True)
    parser.add_argument('--write',action='store_true')
    args=parser.parse_args()
    run(args.workbook,args.write)
