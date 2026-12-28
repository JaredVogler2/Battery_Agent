"""M09–10. Independent full-cell discharge profiles from Qin et al., Fig. 7."""
import argparse
from array import array
import csv
from decimal import Decimal as D
from hashlib import sha256
import io
from itertools import islice, pairwise
from pathlib import Path
from math import fsum
import re
from xml.etree import ElementTree as ET
from zipfile import ZipFile

OUT = Path(__file__).resolve().parents[1]/'results'
SHA = 'c508eb4ecb3bfb0666223d036f25d073aceab8c18e5321cd4c232ee063a6324d'
ARMS = ('control','oxalate')
# Supplementary Table 14, cycle test. NVP, HC, oxalate, total positive, total
# negative, all in mg. The overall positive mass already counts the additive.
MASS = ((59.49,31.94,0.,72.72,33.62),(61.43,32.30,6.83,75.09,34.00))
FACTORS = (.65,.66)
ANCHORS = (4,20,50,100)
WINDOW = range(4,101)


def check(path):
    checksum = sha256()
    with path.open('rb') as f:
        for block in iter(lambda:f.read(2**20),b''):
            checksum.update(block)
    if checksum.hexdigest()!=SHA:
        raise ValueError('unexpected Qin workbook')


def rows(z,sheet):
    strings = [''.join(s.itertext()) for s in ET.fromstring(z.read('xl/sharedStrings.xml'))]
    with z.open(f'xl/worksheets/sheet{sheet}.xml') as f:
        for _,row in ET.iterparse(f):
            if not row.tag.endswith('}row'):
                continue
            data = {}
            for cell in row:
                col = cell.get('r').rstrip('0123456789')
                val = cell.findtext('{*}v')
                if val is not None:
                    data[col] = strings[int(val)] if cell.get('t')=='s' else float(val)
            yield int(row.get('r')),data
            row.clear()


def profiles(z):
    """Stream the 378 MB worksheet in the hash-pinned workbook.

    Validate a single blank row separating charge and discharge in each
    column, then retain the discharge in 0.01 mAh/g and 0.0001 V units.
    """
    (_,arms),(_,ids),(_,units) = islice(rows(z,21),3)
    if arms!={'A':'Without presodiation','GT':'With presodiation'}:
        raise ValueError('profile arms')
    names = list(units)
    if len(names)!=400 or [ids[k] for k in names[::2]]!=list(range(1,101))*2:
        raise ValueError('cycle headers')
    if any('mAh' not in units[k] for k in names[::2]) or any('Voltage' not in units[k] for k in names[1::2]):
        raise ValueError('axes')
    index = {k.encode():i for i,k in enumerate(names)}
    last = [3]*400
    begin = [0]*400
    values = [array('H') for _ in names]
    # Match numerical cells only. The count and branch checks guard against
    # skipping a numerical field. This reader is specific to the pinned XML.
    cell = re.compile(rb'<c r="([A-Z]+)([0-9]+)"[^>]*><v>([^<]*)</v></c>')
    count = 0
    with z.open('xl/worksheets/sheet21.xml') as f:
        carry = b''
        while chunk:=f.read(2**20):
            block = carry+chunk
            end = block.rfind(b'</row>')
            if end<0:
                raise ValueError('unexpected worksheet format')
            carry = block[end+6:]
            for col,key,value in cell.findall(block[:end+6]):
                n = int(key)
                if n<=3:
                    continue
                i = index[col]
                count += 1
                if n!=last[i]+1:
                    if n!=last[i]+2 or begin[i]:
                        raise ValueError('unexpected gap')
                    begin[i] = n
                last[i] = n
                if begin[i]:
                    x = float(value)*(10000 if i%2 else 100)
                    k = round(x)
                    if abs(k-x)>1e-6:
                        raise ValueError('unexpected precision')
                    values[i].append(k)
    if b'<v>' in carry or count!=10378434 or not all(begin) or begin[::2]!=begin[1::2]:
        raise ValueError('incomplete extraction')
    return [dict(enumerate(zip(values[i:i+200:2],values[i+1:i+200:2]),1)) for i in (0,200)]


def work(curve,stop=None):
    """Rectangle and trapezoid work in mWh/g. Stop is on the capacity grid."""
    q,v = curve
    if len(q)!=len(v) or not q or q[0] or not 0<(stop if stop is not None else q[-1])<=q[-1]:
        raise ValueError('invalid discharge branch or stop')
    left = right = 0
    for i in range(1,len(q)):
        if q[i]-q[i-1] not in (0,1):
            raise ValueError('unexpected discharge step')
        if stop is not None and q[i]>stop:
            break
        if q[i]>q[i-1]:
            left += v[i-1]
            right += v[i]
    return left/1e6, (left+right)/2e6, right/1e6


def series(z,sheet,idx,col):
    records = {int(r[idx]):r[col] for n,r in rows(z,sheet) if n>=3 and idx in r}
    if list(records)!=list(range(1,len(records)+1)) or min(records.values())<=0:
        raise ValueError('summary cycle sequence')
    return records


def align(actual,reference,minimum=90):
    """All nonnegative shifts with at least minimum overlapping labels."""
    trials = []
    for lag in range(len(reference)-minimum+1):
        errors = [abs(x-reference[n+lag]) for n,x in actual.items() if n+lag in reference]
        if len(errors)>=minimum:
            trials.append((max(errors),lag,len(errors)))
    if not trials:
        raise ValueError('insufficient overlap')
    trials.sort()
    if len(trials)<2 or trials[0][0]==trials[1][0]:
        raise ValueError('ambiguous match')
    return trials[0],trials[1][0]


def read(path):
    check(path)
    with ZipFile(path) as z:
        sheets = ET.fromstring(z.read('xl/workbook.xml')).find('{*}sheets')
        if [s.get('name') for s in sheets[19:22]]!=['Figure 7e','Figure 7f','Figure 7g']:
            raise ValueError('unexpected sheets')
        curves = profiles(z)
        q = [series(z,20,*pair) for pair in ('AB','DE')]
        v = [series(z,22,*pair) for pair in ('AB','CD')]
        e = [series(z,22,*pair) for pair in ('FG','HI')]
    audits,aligned = [],[]
    for j,name in enumerate(ARMS):
        raw = curves[j]
        cap = {n:c[-1]/100 for n,(c,_) in raw.items()}
        energy = {n:work(row) for n,row in raw.items()}
        means = {n:w[1]/cap[n] for n,w in energy.items()}
        (dq,eq,nq),second_q = align(cap,q[j])
        (dv,eg,nv),second_v = align(means,v[j])
        if dq>1e-8 or nq!=100 or dv>.0004 or not (set(e[j])==set(v[j])==set(range(1,102))):
            raise ValueError('failed alignment checks')
        gaps = [abs(e[j][n+eg]/FACTORS[j]-w[1]) for n,w in energy.items() if n+eg in e[j]]
        ratios = [e[j][n+eg]/(cap[n]*v[j][n+eg]) for n in raw if n+eg in e[j]]
        audits.append(dict(arm=name, e_minus_f=eq, q_overlap=nq, max_gap_mAh_g=dq,
                           next_max_gap_mAh_g=second_q, g_minus_f=eg, V_overlap=nv,
                           max_gap_V=dv, next_max_gap_V=second_v,
                           ratio_low=min(ratios),ratio_high=max(ratios),
                           table_active_ratio=factor(MASS[j],'active'),max_gap_Wh_kg_NVP=max(gaps),
                           discharge_rows=sum(len(a) for a,_ in raw.values()),
                           zero_steps=sum(len(a)-1-a[-1] for a,_ in raw.values())))
        # Working index k = Fig 7e cycle minus 3 in both arms.
        record = {}
        for k in WINDOW:
            f = k+3-eq
            g = f+eg
            record[k] = dict(q=cap[f],curve=raw[f],left=energy[f][0],trap=energy[f][1],
                             right=energy[f][2],reported=e[j][g]/FACTORS[j],
                             mean_voltage=v[j][g]*cap[f])
        aligned.append(record)
    lag = [r['g_minus_f']-r['e_minus_f'] for r in audits]
    return audits,aligned,original_labels(q,v,e,lag)


def factor(masses,basis):
    p,h,salt,pos,neg = masses
    if min(p,h,pos,neg)<=0 or salt<0 or pos<p+salt or neg<h:
        raise ValueError('invalid masses')
    return p/dict(NVP=p,active=p+h,active_plus_salt=p+h+salt,electrodes=pos+neg)[basis]


def account(records):
    totals = []
    for j,r in enumerate(records):
        if any(records[0][k]['q']>=records[1][k]['q'] for k in WINDOW):
            raise ValueError('common window is not always the control')
        common = fsum(work(r[k]['curve'],records[0][k]['curve'][0][-1])[1] for k in WINDOW)
        totals.append(dict(arm=ARMS[j], common_NVP_Wh_kg=common,
                           **{key+'_NVP_Wh_kg':fsum(x[key] for x in r.values())
                              for key in ('left','trap','right','reported')}))
    return totals


def envelope(q,w,anchors=ANCHORS):
    """Use only anchor energies in the prediction. Score every withheld value."""
    if set(q)!=set(w) or min(q.values())<=0 or min(w.values())<=0:
        raise ValueError('invalid series')
    if sorted(set(anchors))!=list(anchors) or min(q)!=anchors[0] or max(q)!=anchors[-1]:
        raise ValueError('bad coverage')
    direct = sum(w[k] for k in anchors)
    low = high = 0.
    errors = {}
    for a,b in pairwise(anchors):
        u,v = sorted((w[a]/q[a],w[b]/q[b]))
        for n in range(a+1,b):
            low += u*q[n]
            high += v*q[n]
            errors[n] = max(0,1-w[n]/(u*q[n]),w[n]/(v*q[n])-1)
    if not errors:
        raise ValueError('no withheld points')
    worst = max(errors,key=errors.get)
    return dict(direct=direct,missing_low=low,missing_high=high,
                observed=fsum(w.values()),misses=sum(x>1e-12 for x in errors.values()),
                miss_indices=' '.join(str(k) for k,v in errors.items() if v>1e-12),
                worst_k=worst if errors[worst]>1e-12 else 0,
                excursion_pct=100*errors[worst])


def challenge(records):
    checks,gains = [],[]
    for key in ('trap','left','right','reported','mean_voltage'):
        pair = []
        for j,arm in enumerate(records):
            q = {k:r['q'] for k,r in arm.items()}
            w = {k:r[key] for k,r in arm.items()}
            result = envelope(q,w)
            pair.append(result)
            checks.append(dict(method=key,arm=ARMS[j],**result))
        for basis in ('NVP','active','active_plus_salt','electrodes'):
            x,y = [factor(masses,basis) for masses in MASS]
            if key=='reported' and basis=='active':
                x,y = FACTORS
            a,b = pair
            amin = x*(a['direct']+a['missing_low'])
            amax = x*(a['direct']+a['missing_high'])
            bmin = y*(b['direct']+b['missing_low'])
            bmax = y*(b['direct']+b['missing_high'])
            gains.append(dict(method=key,basis=basis,control_Wh_kg=x*a['observed'],
                oxalate_Wh_kg=y*b['observed'],actual_pct=100*(y*b['observed']/(x*a['observed'])-1),
                lower_pct=100*(bmin/amax-1),upper_pct=100*(bmax/amin-1),
                tie_excursion_pct=100*(bmin-amax)/(x*a['missing_high']+y*b['missing_low'])))
    return checks,gains


def voltage_box(curve):
    """Exact mean-voltage extremes under independent display-rounding boxes.

    q in 0.01 mAh/g, v in 0.0001 V, the first q fixed at zero.
    Use half a capacity tick and half a voltage tick as integer units.
    """
    q,v = curve
    # m[i] is the midpoint voltage over interval i in half-ticks.
    m = [a+b for a,b in pairwise(v)]
    total = sum(2*(b-a)*s for (a,b),s in zip(pairwise(q),m,strict=True))
    lo = hi = total
    i = 1
    while i<len(q):
        k = i+1
        while k<len(q) and q[k]==q[i]:
            k += 1
        bottom = 0 if not q[i] else -1
        # Within each equal-q block an extreme sequence has a lower prefix
        # and an upper suffix. Raising the suffix inserts a step at the cut.
        baseline = bottom*m[i-1]
        if k==len(q):
            # The final capacity also appears in the denominator. Either
            # the entire block is low, or the final point is high.
            L = min((lo+baseline)/(2*q[-1]+bottom),
                    (lo+baseline+(1-bottom)*min(m[i-1:]))/(2*q[-1]+1))
            U = max((hi+baseline)/(2*q[-1]+bottom),
                    (hi+baseline+(1-bottom)*max(m[i-1:]))/(2*q[-1]+1))
            return (L-1)/20000,(U+1)/20000
        baseline -= m[k-1]
        lo += baseline+(1-bottom)*min(m[i-1:k])
        hi += baseline+(1-bottom)*max(m[i-1:k])
        i = k
    raise ValueError('empty discharge')


def compatibility(boxes,anchors=ANCHORS):
    """Joint feasibility with one uncertain value per shared checkpoint."""
    feasible = {k:list(boxes[k]) for k in anchors}
    possible = forced = 0
    for a,b in pairwise(anchors):
        if boxes[a][0]<=boxes[b][1]:
            raise ValueError('this test requires separated, decreasing anchors')
        for n in range(a+1,b):
            l,u = boxes[n]
            feasible[a][0] = max(feasible[a][0],l)
            feasible[b][1] = min(feasible[b][1],u)
            possible += int(u>boxes[a][0] or l<boxes[b][1])
            forced += int(l>boxes[a][1] or u<boxes[b][0])
    slack,k = min((u-l,k) for k,(l,u) in feasible.items())
    return dict(individually_possible=possible,individually_forced=forced,
                joint_feasible=slack>=0,limiting_k=k,min_slack_mV=float(1000*slack))


def original_labels(q,v,e,lag):
    """Sensitivity using 7e cycles 4 through 100 even without profile overlap."""
    data = []
    for j,name in enumerate(ARMS):
        averaged = {k:v[j][k+lag[j]] for k in WINDOW}
        published = {k:e[j][k+lag[j]] for k in WINDOW}
        capacities = {k:q[j][k] for k in WINDOW}
        boxes = display_boxes(averaged)
        result = compatibility(boxes)
        score = envelope(capacities,{k:capacities[k]*averaged[k] for k in WINDOW})
        test = envelope(capacities,published)
        data.append(dict(arm=name,voltage_misses=score['miss_indices'],
                         worst_excursion_pct=score['excursion_pct'],**result,
                         energy_lower_Wh_kg=test['direct']+test['missing_low'],
                         reported_Wh_kg=test['observed'],
                         energy_upper_Wh_kg=test['direct']+test['missing_high']))
    return data


def display_boxes(avg):
    return {k:tuple(D(2*round(v*100000)+d)/200000 for d in (-1,1)) for k,v in avg.items()}


def rounding(records):
    out = []
    for j,arm in enumerate(records):
        avg = {k:r['mean_voltage']/r['q'] for k,r in arm.items()}
        displays = display_boxes(avg)
        curves = {k:voltage_box(r['curve']) for k,r in arm.items()}
        for source,boxes in [('profiles',curves),('average',displays)]:
            out.append(dict(arm=ARMS[j],source=source,**compatibility(boxes)))
    return out


def save(name,rows,write):
    stream = io.StringIO()
    writer = csv.DictWriter(stream,fieldnames=list(rows[0]),lineterminator='\n')
    writer.writeheader()
    for r in rows:
        writer.writerow({k:f'{x:.8f}' if isinstance(x,float) else x for k,x in r.items()})
    path = OUT/f'profiles_{name}.csv'
    raw = stream.getvalue().encode()
    if write:
        path.write_bytes(raw)
    elif path.read_bytes()!=raw:
        raise ValueError(f'{path.name} changed')


def run(path,write=False):
    audit,records,indexed = read(path)
    checks,gains = challenge(records)
    for key,rows in [('alignment',audit),('work',account(records)),('anchors',checks),('gains',gains),
                     ('rounding',rounding(records)),('index',indexed)]:
        save(key,rows,write)
    print('Verified 200 Qin discharge profiles, alignment, work and sparse energy checks.')


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',type=Path,required=True)
    parser.add_argument('--write',action='store_true')
    args = parser.parse_args()
    run(args.source,args.write)
