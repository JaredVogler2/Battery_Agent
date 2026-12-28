"""C63–64. Single-particle fits from Roehrich & Sepunaru (2024), Table S1."""
import argparse
import csv
from dataclasses import dataclass
from hashlib import sha256
from io import StringIO
from itertools import combinations, groupby, permutations
from math import exp, log, sqrt
from pathlib import Path
from statistics import fmean, median

OUT = Path(__file__).resolve().parents[1] / 'results'
PDF_SHA = '0a4910fd1f9f72b1bdf534a3224726541e8acec72b5b9e9290a543de92e02455'
TEXT_SHA = 'ff4fd6ba20a74f71fa92dcfb2333cdb0f59e14eb97b1d55f4cbaa4df6a031c7e'
BOXES = [(15,115),(157,260),(416,520),(798,933),(940,1056),(1095,1225),(1270,1375)]
# Hand-read individual symbol positions in this PDF's embedded raster.
# Coordinates are zero-based (row, retained column, symbol).
SEEDS = {(0,0,0):'6',(0,0,1):'5',(0,0,2):'0',(0,2,1):'.',(0,2,2):'9',
         (0,2,3):'7',(0,3,3):'4',(0,3,4):'2',(0,4,0):'1',(0,4,1):'3',
         (1,4,1):'8',(0,5,4):'E',(0,5,5):'-',(1,3,3):'5'}


@dataclass(frozen=True)
class Particle:
    u: float            # first SEM side, nm
    v: float            # second SEM side, nm
    r: float            # charge transfer resistance, Gohm
    d: float            # diffusion resistance, Gohm
    c: float            # intercalation capacitance, pF
    diffusion: float    # reported D, m^2/s
    current: float      # reported j0, A/m^2

    @property
    def area(self):
        return self.u*self.v

    @property
    def tau(self):
        return self.d*self.c  # ms


def glyphs(ink,a,b,y):
    """Read dark-pixel column runs, removing the vertical margin."""
    for nonempty,indices in groupby(range(a,b),lambda i:any(ink[j][i] for j in range(y,y+28))):
        if nonempty:
            left,*rest = indices
            right = (rest[-1] if rest else left)+1
            yield tuple(row[left:right] for row in ink[y:y+28] if any(row[left:right]))


def read(path):
    """Exact digit matching for the hash-pinned Table S1 image, not general OCR."""
    if sha256(path.read_bytes()).hexdigest()!=PDF_SHA:
        raise ValueError('unexpected supplement')
    import fitz
    with fitz.open(path) as doc:
        page = doc[6]
        if 'Table S1' not in page.get_text() or len(page.get_images())!=1:
            raise ValueError('Table S1 not found')
        ref,mask,w,h = page.get_images()[0][:4]
        pix = fitz.Pixmap(fitz.Pixmap(doc,ref),fitz.Pixmap(doc,mask))
        if (w,h,pix.n)!=(1401,558,4):
            raise ValueError('image dimensions')
        pixels = pix.samples
    # Premultiplied black text composited against white. Colour channels agree.
    ink = [bytes(pixels[i]+255-pixels[i+3]<128 for i in range(4*w*j,4*w*(j+1),4))
           for j in range(h)]
    chars = [[list(glyphs(ink,a,b,65+30*i)) for a,b in BOXES] for i in range(16)]
    templates = {chars[i][j][k]:character for (i,j,k),character in SEEDS.items()}
    text = ''.join(' '.join(''.join(templates[g] for g in word) for word in row)+'\n'
                   for row in chars)
    if sha256(text.encode()).hexdigest()!=TEXT_SHA:
        raise ValueError('Table S1 character verification failed')
    return [Particle(*map(float,line.split())) for line in text.splitlines()]


def audit(data):
    """Independent rounding checks. Preserve measured side estimates as given."""
    low,high = [],[]
    d_errors,j_errors = [],[]
    consistent = 0
    for p in data:
        # Thermal voltage (mV) inferred by assuming rectangular contact.
        low.append((p.r-.005)*(p.current-.05)*p.area*1e-6)
        high.append((p.r+.005)*(p.current+.05)*p.area*1e-6)
        j_errors.append(abs(p.current*p.r*p.area*1e-6/25.693-1))
        # Published diffusion length of 20 nm and time constant in ms.
        k = (20e-9)**2*1000/3
        unit = 10**(int(f'{p.diffusion:.2e}'.split('e')[1])-2)
        d_errors.append(abs(p.diffusion*p.tau/k-1))
        consistent += (k/((p.d+.0005)*(p.c+.005))<=p.diffusion+unit/2 and
                       k/((p.d-.0005)*(p.c-.005))>=p.diffusion-unit/2)
    return dict(n=len(data),distinct_dimensions=len({(p.u,p.v) for p in data}),
                thermal_low_mV=max(low),thermal_high_mV=min(high),D_consistent=consistent,
                max_j0_discrepancy_pct=100*max(j_errors),max_D_discrepancy_pct=100*max(d_errors))


def compare(data):
    """No fitted powers. Predict each dimension group using all other particles."""
    laws = {
        'conductance':(lambda p:1/p.r,{'constant':lambda p:1,'footprint':lambda p:p.area,
                                        'active_area':lambda p:p.c**(2/3),'active':lambda p:p.c}),
        'time':(lambda p:p.tau,{'constant':lambda p:1,'footprint':lambda p:p.area,
                                 'active_area':lambda p:p.c**(2/3)})}
    group = [tuple(sorted((p.u,p.v))) for p in data]
    for target,(measure,models) in laws.items():
        for label,predictor in models.items():
            residual = [log(measure(p)/predictor(p)) for p in data]
            errors = [abs(v-median(z for z,t in zip(residual,group) if t!=g))
                      for v,g in zip(residual,group)]
            yield dict(target=target,law=label,mean_abs_log=fmean(errors),
                       typical_factor=exp(fmean(errors)),median_factor=exp(median(errors)),
                       worst_factor=exp(max(errors)),range_ratio=exp(max(residual)-min(residual)),
                       in_sample_minimax_factor=exp((max(residual)-min(residual))/2))


def cycles(n):
    """Every simple directed cycle, up to cyclic rotation."""
    for k in range(2,n+1):
        for subset in combinations(range(n),k):
            for tail in permutations(subset[1:]):
                yield (subset[0],*tail)


def solve(boxes,weights):
    """Uniform log tolerance for row + column effects.

    Each transformed entry must equal row_i + col_j in an interval expanded
    by weights[j] * tolerance. At most one column is fixed (weight zero).
    """
    n = len(weights)
    if min(weights)<0 or sum(w==0 for w in weights)>1 or n<2 or not boxes:
        raise ValueError('invalid tolerance weights or observation count')
    if any(len(row)!=n or any(lo>hi for lo,hi in row) for row in boxes):
        raise ValueError('malformed intervals')
    # The overlap of row intervals requires col_j - col_k >= edge[j][k]
    # minus the two scaled allowances. All edges are tight lower constraints.
    edge = [[max(row[j][0]-row[k][1] for row in boxes) for k in range(n)] for j in range(n)]
    def required(path):
        numerator = sum(edge[j][k] for j,k in zip(path,path[1:]+path[:1]))
        return numerator/(2*sum(weights[j] for j in path))
    delta,active = max((required(path),path) for path in cycles(n))
    delta = max(0.,delta)
    # Recover feasible column offsets by longest paths from a zero super-source.
    columns = [0.]*n
    for _ in range(n-1):
        columns = [max(columns[j],max(columns[k]+edge[j][k]-(weights[j]+weights[k])*delta
                                     for k in range(n))) for j in range(n)]
    for row in boxes:
        lo = max(p-c-w*delta for (p,_),c,w in zip(row,columns,weights))
        hi = min(q-c+w*delta for (_,q),c,w in zip(row,columns,weights))
        if lo>hi+1e-11:
            raise ArithmeticError('infeasible recovered row')
    return delta,active


def model(data,powers,rounding,sem,fields=(0,1,2)):
    """Log-box transformation of the raw circuit fits, accounting for power signs."""
    names = [('Rct','Cd','Rd')[j] for j in fields]
    weights = [1/abs(powers[j]) for j in fields]
    if sem is not None:
        weights.append(0.)
        names.append('SEM')
    boxes = []
    for p in data:
        row = []
        for j in fields:
            x = (p.r,p.c,p.d)[j]
            h = (.005,.005,.0005)[j] if rounding else 0.
            row.append(tuple(sorted((log(x-h)/powers[j],log(x+h)/powers[j]))))
        if sem is not None:
            length = sqrt(p.area)
            row.append((log(length*(1-sem)),log(length*(1+sem))))
        boxes.append(row)
    return names,boxes,weights


def stress(data):
    for law,powers in [('self_similar',(-2,3,-1)),('fixed_depth',(-2,3,-3)),
                       ('area_only',(-2,2,-2))]:
        for sem in (None,0.,.10):
            for rounding in (False,True):
                names,boxes,weights = model(data,powers,rounding,sem)
                scores = {}
                for removed in (0,1,2):
                    values = [solve([row for i,row in enumerate(boxes) if i not in skip],weights)
                              for skip in combinations(range(len(data)),removed)]
                    best,active = min(values)
                    scores[removed] = best
                    yield dict(law=law,size='free' if sem is None else f'SEM_{int(100*sem)}pct',
                               rounding=rounding,deleted=removed,subsets=len(values),
                               min_factor=exp(best),worst_subset_factor=exp(max(values)[0]),
                               limiting_cycle='-'.join(names[j] for j in active))
                if not scores[0]>=scores[1]>=scores[2]:
                    raise ArithmeticError('nonmonotone deletion results')


def pairs(data):
    for power in (-1,-3):
        for fields in combinations(range(3),2):
            names,boxes,weights = model(data,(-2,3,power),True,None,fields)
            delta,_ = solve(boxes,weights)
            yield dict(Rd_power=power,observables='_'.join(names),min_factor=exp(delta))


def lower_envelope(lines,l,h):
    """Minimize the upper envelope of affine lower bounds on [l,h].

    At a minimizer the active slopes must straddle zero, unless an
    endpoint is optimal. Verify the result by a matching support line
    or a convex combination of two lines with zero net slope.
    """
    chain = []
    for slope,offset in sorted(set(lines)):
        if chain and slope==chain[-1][0]:
            chain.pop()
        while chain:
            m,b,start = chain[-1]
            cross = (b-offset)/(slope-m)
            if cross>start:
                break
            chain.pop()
        chain.append((slope,offset,cross if chain else float('-inf')))
    candidates = [l,h]+[x for m,b,x in chain if l<x<h]
    value,t = min((max(m*x+b for m,b,_ in chain),x) for x in candidates)
    active = [m for m,b in lines if abs(m*t+b-value)<1e-11]
    if (abs(value-max(m*t+b for m,b in lines))>1e-11 or
            (t!=l and min(active)>1e-11) or (t!=h and max(active)<-1e-11)):
        raise ArithmeticError('invalid minimax bound')
    return value,t


def variable_pair(data,column,half,l,h):
    """Bound the two-observable fit R proportional to C^-s, t=s/(1+s)."""
    lines = []
    for i,j in permutations(data,2):
        r = log((getattr(i,column)-half)/(getattr(j,column)+half))
        c = log((i.c-.005)/(j.c+.005))
        lines.append(((c-r)/2,r/2))
    return lower_envelope(lines+[(0.,0.)],l,h)


def family(data):
    for removed in (0,1,2):
        results = []
        for skip in combinations(range(len(data)),removed):
            subset = [p for k,p in enumerate(data) if k not in skip]
            r,t = variable_pair(subset,'r',.005,.4,.5)
            d,u = variable_pair(subset,'d',.0005,0.,.5)
            s,theta = t/(1-t),u/(1-u)
            # Lower bound comes from each pair of observables alone.
            # For the upper bound try a fixed-time witness when tied for
            # the optimum, then the pairwise minimizer if nonzero.
            powers = [(-2,2/s,-2/s)]
            if theta>0:
                powers.append((-2,2/s,-2*theta/s))
            high,v = min((solve(*model(subset,p,True,None)[1:])[0],-p[2]/p[1]) for p in powers)
            if high+1e-11<max(r,d):
                raise ArithmeticError('invalid power-law relaxation')
            results.append((max(r,d),high,s,v,r,d))
        lower = min(r[0] for r in results)
        _,upper,s,v,r,d = min(results,key=lambda row:row[1])
        if upper-lower>1e-11:
            raise ArithmeticError('continuum lower bound and witness differ')
        yield dict(removed=removed,subsets=len(results),lower_factor=exp(lower),upper_factor=exp(upper),
                   witness_capacity_power=2/s,witness_resistance_power=-v,
                   witness_pair_Rct_Cd=exp(r),witness_pair_Rd_Cd=exp(d),
                   subsets_requiring_over_twofold=sum(row[0]>log(2) for row in results))


def deletion_controls(data):
    results = {}
    for skip in combinations(range(len(data)),2):
        subset = [p for k,p in enumerate(data) if k not in skip]
        predictions = {(row['target'],row['law']):row['mean_abs_log'] for row in compare(subset)}
        for (target,law),v in predictions.items():
            if law!='active_area':
                advantage = v-predictions[target,'active_area']
                results.setdefault((target,law),[]).append(advantage)
    for (target,law),values in results.items():
        yield dict(target=target,baseline=law,subsets=len(values),
                   active_area_wins=sum(g>0 for g in values),
                   min_log_improvement=min(values),max_log_improvement=max(values))


def spread(intervals):
    """Smallest ratio maximum/minimum over positive boxes."""
    return max(1.,max(x for x,y in intervals)/min(y for x,y in intervals))


def contact(data):
    for sem in (0.,.10):
        for removed in (0,1,2):
            areas = []
            lengths = []
            for skip in combinations(range(len(data)),removed):
                rows = [p for i,p in enumerate(data) if i not in skip]
                areas.append(spread([((p.r-.005)*p.area*(1-sem)**2,
                                      (p.r+.005)*p.area*(1+sem)**2) for p in rows]))
                lengths.append(spread([(sqrt((p.d-.0005)*(p.c-.005)/p.area)/(1+sem),
                                        sqrt((p.d+.0005)*(p.c+.005)/p.area)/(1-sem)) for p in rows]))
            r = min(areas)
            yield dict(sem_pct=sem*100,deleted=removed,subsets=len(areas),R_area_ratio=r,
                       contact_only_fraction=1-1/r,area_only_min_coverage_ceiling=1/r,
                       equal_loss_allowance=1-1/sqrt(r),kinetics_ratio_at_half=max(1.,r/4),
                       path_over_size_ratio=min(lengths))


def save(tag,values,write):
    rows = list(values)
    buf = StringIO()
    w = csv.DictWriter(buf,fieldnames=list(rows[0]),lineterminator='\n')
    w.writeheader()
    for row in rows:
        w.writerow({key:f'{x:.9f}' if isinstance(x,float) else x for key,x in row.items()})
    path = OUT/f'particle_kinetics_{tag}.csv'
    raw = buf.getvalue().encode()
    if write:
        path.write_bytes(raw)
    elif path.read_bytes()!=raw:
        raise ValueError('stale '+tag)
    print('Verified',len(rows),path.name)


def run(path,write=False):
    data = read(path)
    save('audit',[audit(data)],write)
    save('heldout',compare(data),write)
    save('joint',stress(data),write)
    save('pairs',pairs(data),write)
    save('family',family(data),write)
    save('contact',contact(data),write)
    save('deletions',deletion_controls(data),write)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--supplement',required=True,type=Path)
    parser.add_argument('--write',action='store_true')
    args=parser.parse_args()
    run(args.supplement,args.write)
