"""M05. Reconstruct Wu et al. 2026 Fig. 4 from Data S1, PMCID PMC13178537."""
import argparse
import csv
from decimal import Decimal as D, localcontext
import hashlib
import io
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

OUT = Path(__file__).resolve().parents[1]/'results'
ZIP_SHA = '9e27a643ed50ed4d7b19076c53eef91251c21e61fe2149a8e927ab417f348af4'
XLSX_SHA = 'ae91ee1829ce442b90b6ed4c02cb1fb922864249b2412f443a0be8cd26d2ffaf'
MOLAR = 4*D('22.98977')+D('55.845')+4*D('15.999')
COLUMNS = 'A B C D Q R S T U V W X Y Z AA AB AC AD AE AF AG'.split()


def budget():
    """Four Na per Na4FeO4, 15 parts additive for 85 parts host, mAh/g host."""
    return 4*D('96485.33212')/D('3.6')/MOLAR*15/85


def sheet(path, columns=COLUMNS):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != ZIP_SHA:
        raise ValueError('wrong Data S1 zip')
    with ZipFile(io.BytesIO(raw)) as z:
        data = z.read('aed4045_data_s1.xlsx')
    if hashlib.sha256(data).hexdigest() != XLSX_SHA:
        raise ValueError('wrong workbook')
    cols = {col:{} for col in columns}
    with ZipFile(io.BytesIO(data)) as z:
        names = [e.get('name') for e in ET.fromstring(z.read('xl/workbook.xml')).find('{*}sheets')]
        if names[3] != 'Fig4':
            raise ValueError('sheet order changed')
        strings = [''.join(e.itertext()) for e in ET.fromstring(z.read('xl/sharedStrings.xml'))]
        with z.open('xl/worksheets/sheet4.xml') as stream:
            for _, row in ET.iterparse(stream):
                if not row.tag.endswith('}row'):
                    continue
                for cell in row:
                    key = cell.get('r').rstrip('0123456789')
                    value = cell.findtext('{*}v')
                    if key in cols and value:
                        cols[key][int(row.get('r'))] = (
                            strings[int(value)] if cell.get('t') == 's' else D(value))
                row.clear()
    for key, name in zip(('A','Q','U','AB'), 'ADEF'):
        if cols[key][1] != 'Fig4'+name or cols[key][2] != 'Without NFO':
            raise ValueError('unexpected control')
    if any(cols[k][2] != 'With NFO' for k in ('C','S','X','AE')):
        raise ValueError('unexpected treatment')
    return cols


def split(q, v):
    """Exactly one reset separates first charge from discharge."""
    if max(q) != max(v) or any(k not in q or k not in v for k in range(4, max(q)+1)):
        raise ValueError('unpaired or missing data')
    rows = [(q[k],v[k]) for k in range(4, max(q)+1)]
    reset, = [i for i in range(1,len(rows)) if rows[i][0] < rows[i-1][0]]
    parts = rows[:reset], rows[reset:]
    if any(curve[0][0] != 0 or curve[-1][0] <= 0 for curve in parts):
        raise ValueError('incomplete branch')
    return parts


def work(curve, end):
    """Area under the piecewise-linear V(Q) trace, in mWh per reported gram."""
    if not 0 <= end <= curve[-1][0]:
        raise ValueError('outside discharge')
    total = D(0)
    for (x,u),(y,v) in zip(curve,curve[1:]):
        if x >= end:
            break
        if y > end:
            v = u+(v-u)*(end-x)/(y-x)
            y = end
        total += (y-x)*(u+v)/2
    return total


def profiles(cols):
    for panel, pairs in [('4A', ('AB','CD')), ('4D', ('QR','ST'))]:
        arms = [split(cols[x],cols[y]) for x,y in pairs]
        common = min(dis[-1][0] for _,dis in arms)
        for flag,(charge,dis) in enumerate(arms):
            a,b = charge[-1][0],dis[-1][0]
            full = work(dis,b)
            shared = work(dis,common)
            yield dict(panel=panel, NFO=flag, charge_mAh_g=a, discharge_mAh_g=b,
                       unreturned_mAh_g=a-b, CE_pct=b*100/a, start_V=charge[0][1],
                       charge_end_V=charge[-1][1], discharge_end_V=dis[-1][1],
                       mean_discharge_V=full/b, work_mWh_g=full, common_mAh_g=common,
                       common_mWh_g=shared, tail_mWh_g=full-shared)


def cycles(cols):
    if any(cols[k][3] != 'CE (%)' for k in ('AD','AG')):
        raise ValueError('unexpected efficiency units')
    pairs = []
    for n in range(1,201):
        if any(cols[k][n+3] != n for k in ('AB','AE')):
            raise ValueError('cycle mismatch')
        pairs.append(tuple(cols[k][n+3] for k in ('AC','AD','AF','AG')))
    # Capacity columns in the five-bar panel and the cycle panel coincide
    # to the precision of the bars. Do not assume the 4D traces are these cells.
    for k,n in enumerate((1,4,20,50,100),4):
        for col,j in (('V',0),('Y',2)):
            if abs(cols[col][k]-pairs[n-1][j]) > D('.005'):
                raise ValueError('cycle and summary disagree')
    return pairs


def curve(pairs, shift=D(0)):
    """At fixed reported discharges, favorable CE changes in percentage points."""
    prev0 = prev1 = D(0)
    for n,(q0,e0,q1,e1) in enumerate(pairs,1):
        if min(q0,q1,e0-shift,e1+shift) <= 0:
            raise ValueError('nonpositive capacity or efficiency')
        c0,c1 = q0*100/(e0-shift),q1*100/(e1+shift)
        peak0,peak1 = prev0+c0,prev1+c1
        prev0,prev1 = peak0-q0,peak1-q1
        yield dict(cycle=n, delta_discharge_mAh_g=q1-q0, delta_charge_mAh_g=c1-c0,
                   cumulative_net_control_mAh_g=prev0, cumulative_net_NFO_mAh_g=prev1,
                   through_charge_control_mAh_g=peak0, through_charge_NFO_mAh_g=peak1,
                   difference_mAh_g=peak1-peak0, excess_mAh_g=peak1-peak0-budget())


def sensitivity(pairs, shift):
    rows = list(curve(pairs,shift))
    over = [r['cycle'] for r in rows if r['excess_mAh_g'] > 0]
    peak = max(rows, key=lambda r:r['difference_mAh_g'])
    # Also allow a constant multiplicative adjustment to both capacities
    # in each arm, leaving CE and the assumed dose per host unchanged.
    def scale_needed(r):
        a,b = r['through_charge_control_mAh_g'],r['through_charge_NFO_mAh_g']
        if min(a,b)<=0:
            raise ValueError('positive endpoints needed for calibration test')
        return max(D(0),r['excess_mAh_g']/(a+b))
    tight = max(rows,key=scale_needed)
    return dict(CE_shift_pp=shift, first_over=over[0] if over else '',
                cycles_over=len(over), maximum_cycle=peak['cycle'],
                maximum_mAh_g=peak['difference_mAh_g'], budget_mAh_g=budget(),
                maximum_excess_mAh_g=peak['excess_mAh_g'],
                required_scale_fraction=scale_needed(tight),
                scale_binding_cycle=tight['cycle'] if over else '')


def sensitivities(pairs):
    # Monotone search on a millionth of a percentage point grid.
    lo,hi = 0,100000
    def point(k):
        return sensitivity(pairs,D(k)/1000000)
    if not point(lo)['cycles_over'] or point(hi)['cycles_over']:
        raise ValueError('unbracketed threshold')
    while hi-lo > 1:
        mid = (lo+hi)//2
        if point(mid)['cycles_over']:
            lo = mid
        else:
            hi = mid
    for k in sorted({0,5000,10000,25000,50000,60000,lo,hi}):
        yield point(k)


def artifact(name, rows, write):
    data = list(rows)
    out = io.StringIO()
    w = csv.writer(out,lineterminator='\n')
    w.writerow(data[0])
    for row in data:
        w.writerow(f'{x:.9f}' if isinstance(x,D) else x for x in row.values())
    path = OUT/f'comparison_{name}.csv'
    if write:
        path.write_text(out.getvalue(),encoding='utf8')
    elif path.read_text(encoding='utf8') != out.getvalue():
        raise ValueError('stale table '+path.name)


def run(source, write=False):
    cols = sheet(source)
    with localcontext() as ctx:
        ctx.prec = 40
        pairs = cycles(cols)
        artifact('profiles',profiles(cols),write)
        artifact('cycles',curve(pairs),write)
        artifact('sensitivity',sensitivities(pairs),write)
    print('Verified Data S1, four profiles, 200 paired cycles and CE sensitivity.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',type=Path,required=True,help='original Data S1 ZIP')
    parser.add_argument('--write',action='store_true')
    args = parser.parse_args()
    run(args.source,args.write)
