"""S10 and S11. Exact inventory sensitivity on equal outputs and recorded settings."""
import csv
from fractions import Fraction as Q
from itertools import accumulate,pairwise
import io
from pathlib import Path
import sys

from output_match import bounds,issues,read,sample
from storage_control import decimal

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT/'results'
LOW,HIGH = Q('1.5'),Q('3.8')
TARGET = Q('3.365')


def save(name,rows,write):
    buf = io.StringIO()
    writer = csv.DictWriter(buf,fieldnames=rows[0],lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    path = RESULTS/(name+'.csv')
    if write:
        path.write_text(buf.getvalue())
    elif path.read_text()!=buf.getvalue():
        raise ValueError('stale '+name)
    print('Verified',len(rows),name,'rows.')


def equal_output():
    """Sharp independent input scale and additive inventory budgets at S09 target."""
    groups = [sample(read(25),'Na_HP',r) for r in ('1','2')]
    if any(issues(c) for gp in groups for g in gp.values() for c in g.values()):
        raise ValueError('S09 prerequisites')
    names = sorted(groups[0]['CC'])
    def limits(group,ids):
        values = [bounds(group[c],TARGET) for c in ids]
        return tuple(sum(getattr(v,k).energy for v in values)/len(ids) for k in ('late','early'))
    for cell in [*names,'pooled']:
        ids = names if cell=='pooled' else [cell]
        for s in map(Q,('0','.001')):
            spans = []
            for g in groups:
                c,d = limits(g['CC'],ids)
                p,q = limits(g['CP'],ids)
                spans.append(((1-s)*c-(1+s)*q,(1+s)*d-(1-s)*p))
            (l,h),(u,v) = spans
            erase = max(Q(0),min(-h,u))/2
            equal = max(Q(0),u-h,l-v)/4
            if max(l,u)-2*equal>min(h,v)+2*equal:
                raise ArithmeticError('no overlap at equalizing adjustment')
            yield dict(cell=cell,output_Wh='3.365',input_scale=decimal(s,digits=3),
                       first_lo_mWh=decimal(1000*l,-1),first_hi_mWh=decimal(1000*h,1),
                       second_lo_mWh=decimal(1000*u,-1),second_hi_mWh=decimal(1000*v,1),
                       swing_lo_mWh=decimal(1000*(u-h),-1),swing_hi_mWh=decimal(1000*(v-l),1),
                       erase_mWh=decimal(1000*erase),equalize_mWh=decimal(1000*equal))


def extrema(path,w,anchors=(),band=None,convex=True):
    """Support of sum w_j*(U(x[j+1])-U(x[j])) under bounded path slopes.

    Across all visited charge levels only segment slopes matter. At each
    anchor, the voltage interval must intersect the subgradient of U.
    """
    if band is None:
        anchors = ()
    if (len(path)!=len(w)+1 or (anchors and
            (band<0 or any(not LOW<=v<=HIGH for x,v in anchors)
             or any(a>=b or p>q for (a,p),(b,q) in pairwise(anchors))))):
        raise ValueError('unsupported anchor order')
    knots = sorted(set(path)|{x for x,v in anchors})
    coeff,lo,hi = [],[],[]
    for l,h in pairwise(knots):
        signed = sum(t*((u<=l and h<=v)-(v<=l and h<=u)) for t,u,v in zip(w,path,path[1:]))
        coeff.append((h-l)*signed)
        lo.append(max([LOW]+[p-band for x,p in anchors if x<=l]))
        hi.append(min([HIGH]+[p+band for x,p in anchors if x>=h]))
    if not convex:
        if anchors:
            raise ValueError('anchor interpretation requires convexity')
        return tuple(sum(op(a*LOW,a*HIGH) for a in coeff) for op in (min,max))
    # Layer-cake representation. Above each voltage level the chosen
    # slopes occupy a suffix. Its allowed cut interval moves to the right.
    levels = sorted({LOW,HIGH,*lo,*hi})
    tails = list(accumulate(reversed(coeff),initial=Q(0)))[::-1]
    lower = upper = LOW*tails[0]
    cuts = (0,0)
    for a,b in pairwise(levels):
        start = sum(v<b for v in hi)
        stop = sum(v<b for v in lo)
        options = [(tails[k],k) for k in range(start,stop+1)]
        small,i = min(options)
        large,j = max(options)
        if i<cuts[0] or j<cuts[1]:
            raise ArithmeticError('suffix nesting')
        cuts = i,j
        lower += (b-a)*small
        upper += (b-a)*large
    return lower,upper


def trajectories(temp,source):
    """Counter, independent integration or paired Ah-channel sensitivity."""
    audit = read(temp)
    with (RESULTS/'inventory_boundaries.csv').open() as f:
        anchors = [r for r in csv.DictReader(f) if int(r['temp_C'])==temp]
    names = sorted({r['cell'] for r in anchors})
    rates = sorted({r['rate'] for r in anchors if r['rate']},key=Q)
    if len(names)!=4 or len(anchors)!=24 or len(rates)!=5:
        raise ValueError('unexpected boundaries')
    by_key = {(r['cell'],r['rate'],r['mode']+r['repeat']):r for r in audit if r['model']=='Na_HP'}
    cases = {}
    drift = {'counter':Q(0),'right':Q(0),'higher_in':Q('.0001'),'lower_in':Q('-.0001')}[source]
    for name in names:
        rests = sorted((r for r in anchors if r['cell']==name),key=lambda r:int(r['boundary']))
        if [r['rate'] for r in rests]!=rates+['']:
            raise ValueError('rate sequence')
        energy,net = [],[]
        for r in rests[:-1]:
            for mode in ('CC1','CC2','CP1','CP2'):
                record = by_key[name,r['rate'],mode]
                if record['model']!='Na_HP':
                    raise ValueError('cell model')
                def value(direction,unit):
                    if source=='right':
                        return Q(r[f'{mode}_{direction}_{unit}'])
                    return Q(record[f'{direction}put_{unit}'])
                energy.append((value('in','Wh'),value('out','Wh')))
                net.append((1+drift)*value('in','Ah')-(1-drift)*value('out','Ah'))
        path = list(accumulate(net,initial=Q(0)))
        proxy = tuple((path[4*j],Q(r['voltage_V'])) for j,r in enumerate(rests))
        cases[name] = energy,path,proxy
    return rates,cases


def objective(index,cases):
    """Order is CC1, CC2, CP1, CP2. Positive favors CP."""
    j = 4*index
    I,O = [[sum(e[k][i] for e,_,_ in cases.values()) for k in range(j,j+4)] for i in range(2)]
    first,second = (I[k]/O[k]-I[k+2]/O[k+2] for k in (0,1))
    weights = [Q(sign)/o for sign,o in zip((1,-1,-1,1),O)]
    return first,second,weights,sum(p/q for p,q in zip(I,O))


def proxy_boundary(raw,weights,cases):
    """Smallest symmetric voltage band permitting zero mean repeat change, in µV."""
    def possible(micro):
        lo = hi = raw
        for _,x,anchors in cases.values():
            l,h = extrema(x,weights,anchors,Q(micro,10**6))
            lo,hi = lo+l,hi+h
        return lo<=0<=hi
    l,h = 0,2300000
    if possible(l):
        return 0,0
    if not possible(h):
        return '',''
    while h-l>1:
        m = (l+h)//2
        if possible(m):
            h = m
        else:
            l = m
    return l,h


def analyze(temp,source,rate,index,cases,label):
    # The sweep objective shares one function across all five settings.
    indices = range(5) if index is None else [index]
    n = len(indices)
    blocks = [objective(i,cases) for i in indices]
    first,second,independent = (sum(b[k] for b in blocks)/n for k in (0,1,3))
    weights = [w/n for b in blocks for w in b[2]]
    raw = second-first
    j = 4*indices[0]
    row = dict(temp_C=temp,source=source,cell=label,rate=rate,
               first=decimal(1000*first),second=decimal(1000*second),change=decimal(1000*raw))
    linear = Q(0)
    bands = {'bounded':None,'convex':None,'rest0':0,'rest25':25,'rest50':50,'rest100':100}
    ranges = {k:[raw,raw] for k in bands}
    for e,x,anchors in cases.values():
        path = x[j:j+len(weights)+1]
        if any(e[k][0]-HIGH*max(0,x[k+1]-x[k])<=e[k][1] for k in range(j,j+len(weights))):
            raise ArithmeticError('adjusted input smaller than output')
        linear += sum(w*(b-a) for w,(a,b) in zip(weights,pairwise(path)))
        for name,mv in bands.items():
            lo,hi = extrema(path,weights,anchors,Q(mv,1000) if mv is not None else None,
                            convex=name!='bounded')
            ranges[name][0] += lo
            ranges[name][1] += hi
    row['linear_V'] = decimal(-raw/linear) if linear else ''
    row['linear_zero'] = bool(linear and LOW<=-raw/linear<=HIGH)
    for k,(lo,hi) in ranges.items():
        if not lo<=hi:
            raise ArithmeticError('range')
        row.update({k+'_lo':decimal(1000*lo,-1),k+'_hi':decimal(1000*hi,1),
                    k+'_zero':lo<=0<=hi})
    for a,b in pairwise(('rest0','rest25','rest50','rest100','convex','bounded')):
        if not ranges[b][0]<=ranges[a][0]<=ranges[a][1]<=ranges[b][1]:
            raise ArithmeticError('nested bounds')
    # Input-only gain stress. Hold output, net Ah and proxy assumptions fixed.
    lo,hi = ranges['rest50']
    gap = max(Q(0),lo,-hi)
    row['rest50_independent_pct'] = decimal(100*gap/independent)
    row['rest50_common_pct'] = decimal(100*gap/abs(raw)) if raw else ''
    # Independent perturbations of each net charge by <=0.1 mAh.
    # The cumulative displacement at the start of pair i is <= i*delta.
    uncertainty = len(cases)*sum(abs(w)*(HIGH+i*(HIGH-LOW)) for i,w in enumerate(weights))/10000
    row['net_error_outer_lo'] = decimal(1000*(ranges['convex'][0]-uncertainty),-1)
    row['net_error_outer_hi'] = decimal(1000*(ranges['convex'][1]+uncertainty),1)
    row['proxy_lo_uV'],row['proxy_hi_uV'] = (
        proxy_boundary(raw,weights,cases) if index is None else ('',''))
    return row


def contrasts():
    for temp in (25,10):
        for source in ('counter','right','higher_in','lower_in'):
            rates,cases = trajectories(temp,source)
            for i,rate in enumerate(rates):
                for cell,value in cases.items():
                    yield analyze(temp,source,rate,i,{cell:value},cell)
                yield analyze(temp,source,rate,i,cases,'pooled')
            yield analyze(temp,source,'sweep',None,cases,'pooled')


def run(write=False):
    save('inventory_budgets',list(equal_output()),write)
    save('inventory_contrasts',list(contrasts()),write)


if __name__=='__main__':
    run('--write' in sys.argv)
