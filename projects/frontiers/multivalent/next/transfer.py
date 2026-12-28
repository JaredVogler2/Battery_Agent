"""F08. Cross-source tests for portability of ion migration barrier differences."""
import argparse
from collections import Counter, defaultdict
import csv
from fractions import Fraction as Q
from hashlib import sha256
from io import StringIO
from itertools import combinations, product
import json
from math import dist
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from spinel import RAW

KNOWN = 'canepa2017odyssey'
DIV = ('Mg', 'Ca', 'Zn', 'Sr')
MONO = ('Li', 'Na', 'K', 'Rb')
PAIRS = list(combinations(DIV, 2)) + list(combinations(MONO, 2))
PRIMARY = 'Mg/Ca'


def text(rows):
    out = StringIO()
    writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator='\n')
    writer.writeheader()
    for row in rows:
        writer.writerow({k: f'{float(v):.6f}' if isinstance(v, (float, Q)) else v
                         for k, v in row.items()})
    return out.getvalue()


def motion(rec):
    a, b = rec['structure_ini'], rec['structure_fin']
    if a['elements'] != b['elements'] or a['cartesian'] or b['cartesian']:
        raise ValueError('Structure format changed')
    lengths = []
    for x, y in zip(a['coords'], b['coords'], strict=True):
        ds = [v-u-round(v-u) for u, v in zip(x, y, strict=True)]
        dr = [sum(f*t for f,t in zip(ds, col)) for col in zip(*a['lattice_mat'])]
        lengths.append(dist(dr, (0, 0, 0)))
    p, q = sorted(range(len(lengths)), key=lengths.__getitem__)[-2:]
    if lengths[q] < .5 or lengths[p] > lengths[q]/2:
        return None
    elements = Counter(a['elements'])
    species = a['elements'][q]
    n = elements.pop(species)
    host = ''.join(k+str(v) for k,v in sorted(elements.items()))
    return species, n, host, lengths[q]


def extract(root):
    from openpyxl import load_workbook
    for name, digest in RAW.items():
        if sha256((root / name).read_bytes()).hexdigest() != digest:
            raise ValueError('Unexpected file: '+name)
    records = json.loads((root/'EM-COMPLETE-DATASET.json').read_bytes())
    book = load_workbook(root/'TABULATION-GIT-HUB.xlsx', read_only=True, data_only=True)
    try:
        rows = list(book['COMPLETE-TABUATION'].values)
    finally:
        book.close()
    by_name = {r[6]:(i,r) for i,r in enumerate(rows[1:],2)}
    if (len(by_name)!=619 or len(records)!=619
            or rows[0][8]!='MACE-RELAX' or set(by_name)!={r['sys_name'] for r in records}):
        raise ValueError('Join error')
    counts = Counter(absent_prediction=0)
    groups = defaultdict(lambda:defaultdict(list))
    for rec in records:
        counts['records'] += 1
        move = motion(rec)
        if move is None:
            counts['unclear_motion'] += 1
            continue
        ion, n, host, length = move
        if ion not in DIV+MONO:
            counts['other_species'] += 1
            continue
        source = rec['bibtex'].strip().split(',')[0].split('{')[-1]
        key = (source, rec['crystal_class'], rec['space_group'].strip(), rec['XC'], host, n)
        groups[key][ion].append((rec, length))
        counts['eligible_records'] += 1
    data = []
    counts['groups'] = len(groups)
    for key, ions in sorted(groups.items()):
        for i,j in PAIRS:
            if i not in ions or j not in ions:
                continue
            counts['candidate_pairs'] += 1
            if len(ions[i])!=1 or len(ions[j])!=1:
                counts['multiple_paths'] += 1
                continue
            row = dict(pair=i+'/'+j, source=key[0], family=key[1], symmetry=key[2],
                       xc=key[3], host=key[4], n=key[5])
            for k,s in enumerate((i,j),1):
                (obj, length), = ions[s]
                name = obj['sys_name']
                index, cells = by_name[name]
                if abs(cells[7]-obj['target'])>1e-9:
                    raise ValueError('Unequal target labels: '+name)
                if cells[8] is None:
                    break
                values = (obj['jid'],name,index,length,1000*Q(str(obj['target'])),
                          1000*Q(str(cells[8])))
                cols = ('jid','name','xlsx','distance_A','target_meV','relaxed_meV')
                row.update({c+str(k):v for c,v in zip(cols, values, strict=True)})
            else:
                data.append(row)
                counts['complete_pairs'] += 1
                counts['previous_source_pairs'] += int(key[0]==KNOWN)
                continue
            counts['absent_prediction'] += 1
    return data,[dict(counts)]


METHODS = ('zero','raw','constant','offset','affine')


def point(row):
    return dict(pair=row['pair'], source=row['source'],
                tag=row['name1']+' / '+row['name2'],
                x=Q(row['relaxed_meV2'])-Q(row['relaxed_meV1']),
                y=Q(row['target_meV2'])-Q(row['target_meV1']),
                ratio=max(Q(row['distance_A1']),Q(row['distance_A2']))/
                      min(Q(row['distance_A1']),Q(row['distance_A2'])))


def weights(data):
    counts = Counter(r['source'] for r in data)
    return [Q(1, len(counts)*counts[r['source']]) for r in data]


def calibrate(train, method):
    """Lower median intercept. An optimal slope is zero or a residual-order breakpoint."""
    if method == 'zero':
        return Q(0),Q(0)
    if method == 'raw':
        return Q(1),Q(0)
    if not train:
        return None
    w = weights(train)
    slopes = {Q(int(method=='offset'))}
    if method=='affine':
        for a,b in combinations(train, 2):
            if a['x']!=b['x']:
                slope = (a['y']-b['y'])/(a['x']-b['x'])
                if slope>0:
                    slopes.add(slope)
    def trial(slope):
        values = sorted((r['y']-slope*r['x'], t) for r,t in zip(train,w))
        mass = Q(0)
        for offset,t in values:
            mass += t
            if 2*mass>=1:
                break
        return sum(t*abs(v-offset) for v,t in values), slope, offset
    _,slope,offset = min(trial(s) for s in slopes)
    return slope,offset


def evaluate(data, subset):
    scores = []
    for source in sorted({r['source'] for r in data}):
        train = [r for r in data if r['source']!=source]
        params = {k:calibrate(train,k) for k in METHODS}
        for r in data:
            if r['source']!=source:
                continue
            result = dict(subset=subset, pair=r['pair'], source=source, tag=r['tag'],
                          target=r['y'], raw=r['x'], hop_ratio=r['ratio'], ntrain=len(train))
            for k,v in params.items():
                a,b = v if v is not None else ('','')
                result[k+'_error'] = a*r['x']+b-r['y'] if v is not None else ''
                if k=='affine':
                    result['slope'],result['intercept'] = a,b
            scores.append(result)
    return scores


def metrics(block, label):
    w = weights(block)
    out = dict(subset=block[0]['subset'],pair=block[0]['pair'], source=label,
               groups=len({r['source'] for r in block}), n=len(block))
    for k in METHODS:
        e = [r[k+'_error'] for r in block]
        out['mae_'+k] = '' if '' in e else sum(abs(v)*t for v,t in zip(e,w))
        for name,part in [('all',block),('over100',[r for r in block if abs(r['target'])>100])]:
            directions = [(r[k+'_error']+r['target'])*r['target'] for r in part
                          if r[k+'_error']!='']
            for s in (-1,0,1):
                col = k+'_'+name+'_'+('wrong','tie','correct')[s+1]
                out[col] = '' if '' in e else sum((v>0)-(v<0)==s for v in directions)
    return out


def monotone(data, u):
    """Exact best-case worst residual with independent ±u on each of four labels."""
    if u < 0:
        raise ValueError('negative uncertainty')
    ordered = [(a,b) for a,b in product(data,repeat=2)
               if a['x']+2*u <= b['x']-2*u and a['y']>b['y']]
    if not ordered:
        return Q(0),None,None
    a,b = max(ordered,key=lambda p:p[0]['y']-p[1]['y'])
    return max(Q(0),(a['y']-b['y'])/2-2*u),a,b


def influence(scores):
    """Post-hoc effect of weighting. Reuse predictions, never refit."""
    for label in ('equal_pairs','equal_sources'):
        for excluded in ['']+sorted({r['source'] for r in scores}):
            part = [r for r in scores if r['source']!=excluded]
            w = weights(part) if label=='equal_sources' else [Q(1,len(part))]*len(part)
            errors = {k:sum(abs(r[k+'_error'])*t for r,t in zip(part,w)) for k in METHODS}
            yield dict(weight=label,excluded=excluded or 'none',n=len(part),**errors)


def monotone_rows(data, subset):
    for u in (0,25,50,75,100,125,150,175,200,Q(809,4),225):
        bound,a,b = monotone(data, u)
        yield dict(subset=subset, pair=data[0]['pair'], n=len(data), uncertainty_meV=u,
                   floor_meV=bound, first=a['tag'] if a else '', second=b['tag'] if b else '',
                   raw_gap=b['x']-a['x'] if a else '', reference_gap=a['y']-b['y'] if a else '')


def tables(rows):
    main = [point(r) for r in rows if r['source']!=KNOWN]
    scores,summary,bounds = [],[],[]
    for i,j in PAIRS:
        k = i+'/'+j
        panel = [r for r in main if r['pair']==k]
        subsets = [('all',panel)]
        if k==PRIMARY:
            subsets.append(('similar_hops',[r for r in panel if r['ratio']<=Q(11,10)]))
            for source in sorted({r['source'] for r in panel}):
                alt = [r for r in panel if r['source']!=source]
                bounds.extend(monotone_rows(alt, 'omit_'+source))
        for name,data in subsets:
            if not data:
                continue
            score = evaluate(data,name)
            scores.extend(score)
            for source in sorted({r['source'] for r in data}):
                summary.append(metrics([r for r in score if r['source']==source],source))
            summary.append(metrics(score,'combined'))
            bounds.extend(monotone_rows(data,name))
    primary = [r for r in scores if r["subset"]=="all" and r["pair"]==PRIMARY]
    return dict(scores=scores, performance=summary, limits=bounds, influence=list(influence(primary)))


def run(root=None, write=False):
    def check(name, rows):
        path = HERE/(name+'.csv')
        if write:
            path.write_text(text(rows))
        elif text(rows)!=path.read_text():
            raise ValueError('Stale results: '+name)
        print('Checked',name,len(rows),'rows')
    if root:
        rows,counts = extract(root)
        check('pairs', rows)
        check('coverage', counts)
    with (HERE/'pairs.csv').open() as f:
        rows = list(csv.DictReader(f))
    for name,result in tables(rows).items():
        check(name,result)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',type=Path)
    parser.add_argument('--write',action='store_true')
    args = parser.parse_args()
    run(args.source,args.write)
