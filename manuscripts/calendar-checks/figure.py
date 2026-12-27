"""Render the A05 and A06 primary cell records with standard-library Python."""
from collections import Counter
import csv
from html import escape
from itertools import groupby
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parents[1] / 'projects' / 'ageing' / 'results'
INK, MUTED = '#172f43', '#425d70'
TEAL, OCHRE = '#006563', '#a3430e'
BG, BAND, GUIDE = '#ffffff', '#f0f5f7', '#c4d2d9'
ROW = 28
LEFT, RIGHT = 255, 739
PLOT = 342
TOP = 246
WIDTH = 1230


def records():
    with (DATA/'calendar_pairs.csv').open() as f:
        primary = [r for r in csv.DictReader(f) if r['baseline']=='00_Init_CUs']
    cells = {r['cell']:r for r in primary}
    with (DATA/'arrival_cells.csv').open() as f:
        rows = list(csv.DictReader(f))
    if len(primary)!=35 or len(cells)!=35 or Counter(r['cell'] for r in rows)!=Counter(cells.keys()):
        raise ValueError('Expected the same 35 distinct primary cells in both files')
    for r in rows:
        a = cells[r['cell']]
        if any(r[k]!=a[k] for k in ('history','storage','suffix')):
            raise ValueError('Mismatched storage assignment')
        r['capacity'] = float(a['retention2'])
        r['energy'] = float(r['arrival_pct'])
        r['short'] = float(r['pause_h']) < 1/24
        if not 86 <= r['capacity'] <= 102 or not -1 <= r['energy'] <= 81:
            raise ValueError('Data outside figure axes')
    if {r['cell'] for r in rows if r['short']} != {'MJBRe017','MJBRe043'}:
        raise ValueError('Short-pause cases changed')
    return sorted(rows, key=lambda r:(int(r['storage']),int(r['suffix']),r['history'],r['cell']))


def render(data):
    groups = [(key,list(items)) for key,items in groupby(data,lambda r:(r['storage'],r['suffix']))]
    height = TOP + len(data)*ROW + len(groups)*12 + 146
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height}" '
           f'viewBox="0 0 {WIDTH} {height}" role="figure" aria-labelledby="title" aria-describedby="desc">',
           '<title id="title">Capacity retention and energy available on return from storage</title>',
           '<desc id="desc">Thirty-five sodium-ion cell records grouped by storage label and '
           'nominal charge target. Each row shows the second reference discharge capacity as '
           'a percentage of baseline and the pre-recharge energy as a percentage of final '
           'full discharge energy. Cells 017 and 043 had short pauses and near-zero energy '
           'on arrival but retained approximately 100 and 97 percent of baseline capacity.</desc>',
           '<g font-family="DejaVu Sans, sans-serif" font-size="17" fill="#172f43">']
    add = out.append

    def box(x,y,w,h,color):
        add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}"/>')

    def label(x,y,value,size=17,color=INK,bold=False,anchor='start'):
        weight = 'bold' if bold else 'normal'
        add(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
            f'fill="{color}" text-anchor="{anchor}">{escape(str(value))}</text>')

    def line(x,y,x2,y2,color=GUIDE,width=1):
        add(f'<path d="M{x} {y} L{x2} {y2}" stroke="{color}" stroke-width="{width}"/>')

    def point(x,y,history):
        if history=='CU10':
            add(f'<circle cx="{x:.3f}" cy="{y}" r="6.3" fill="{TEAL}"/>')
        elif history=='NoCU':
            add(f'<path d="M{x:.3f} {y-8} l8 8 -8 8 -8 -8Z" fill="{OCHRE}"/>')
        else:
            raise ValueError(history)

    def short(x,y):
        add(f'<circle cx="{x:.3f}" cy="{y}" r="10.8" stroke="{INK}" '
            'stroke-width="1.9" fill="none"/>')

    def x1(v):
        return LEFT + (v-86)*PLOT/16

    def x2(v):
        return RIGHT + v*PLOT/80

    box(0,0,WIDTH,height,BG)
    label(34,42,'Capacity retention and energy available on return from storage',30,INK,True)
    label(35,79,'35 commercial sodium-ion cells  /  One cell per row  /  Each panel has its own scale and denominator',18,MUTED)
    point(43,118,'CU10')
    label(61,124,'CU10 · intermediate check-ups',17,TEAL,True)
    point(408,118,'NoCU')
    label(426,124,'NoCU · no intermediate records',17,OCHRE,True)
    short(810,118)
    label(832,124,'Short pause before first discharge',17,INK,True)
    line(32,146,1198,146,INK,1.5)
    label(35,178,'Storage',17,INK,True)
    label(35,200,'and target',16,MUTED)
    label(160,178,'Cell',17,INK,True)
    label(160,200,'ID',16,MUTED)
    label(LEFT,178,'A   Capacity retained after recharge',19,INK,True)
    label(LEFT,201,'Final reference mAh / initial reference mAh',16,MUTED)
    label(RIGHT,178,'B   Energy available before recharge',19,INK,True)
    label(RIGHT,201,'Arrival Wh / final reference Wh',16,MUTED)
    for scale, ticks in [(x1,range(86,103,4)),(x2,range(0,81,20))]:
        for tick in ticks:
            label(scale(tick),232,f'{tick}%',15,MUTED,anchor='middle')
    y=TOP
    for index,((temp,target),rows) in enumerate(groups):
        h = len(rows)*ROW + 12
        if index%2==0:
            box(28,y,1174,h,BAND)
        if index and temp!=groups[index-1][0][0]:
            line(28,y,1202,y,INK,1.8)
        for scale,ticks in [(x1,range(86,103,4)),(x2,range(0,81,20))]:
            for tick in ticks:
                line(scale(tick),y+4,scale(tick),y+h-4)
        add(f'<path d="M{x1(100)} {y+4} v{h-8}" stroke="#718895" stroke-dasharray="4 4"/>')
        label(35,y+h/2-4,f'{temp} °C',19,INK,True)
        label(35,y+h/2+19,f'{target}%',18,MUTED)
        for i,row in enumerate(rows):
            center = y+6+ROW*i+ROW//2
            cap,energy = row['capacity'],row['energy']
            history = row['history']
            color = TEAL if history=='CU10' else OCHRE
            energy_label = f'{energy:.4f}' if energy<0 else f'{energy:.2f}'
            energy_label = energy_label.replace('-','−')+'%'
            caption = (f"{row['cell']}, {temp} °C, {target}% target, {history}. "
                       f"Capacity {cap:.2f}%. Energy {energy_label}. "
                       f"Pause {float(row['pause_h'])*3600:.1f} seconds.")
            add(f'<g role="group" aria-label="{escape(caption)}"><title>{escape(caption)}</title>')
            add('<g aria-hidden="true">')
            label(160,center+6,row['cell'][-3:],17,color,True)
            for x in (x1(cap),x2(energy)):
                point(x,center,history)
                if row['short']:
                    short(x,center)
            label(695,center+6,f'{cap:.2f}%',17,color,anchor='end')
            label(1192,center+6,energy_label,17,color,anchor='end')
            add('</g></g>')
        y+=h
    line(28,y+4,1202,y+4,INK,1.5)
    label(34,y+33,'Reference values use the second full discharge per visit. The dashed line marks 100% of baseline capacity.',16)
    label(34,y+60,'Cells 017 and 043 paused for about 104 seconds versus four hours in the other records.',16)
    label(34,y+87,'The sign of cell 043’s near-zero reading is unresolved. These observations cannot establish a self-discharge rate.',16)
    label(34,y+119,'Bahrke et al. (2026)  /  TUM data DOI 10.14459/2026mp1840745  /  Battery Agent A05 and A06',15,MUTED)
    add('</g></svg>')
    return '\n'.join(out)+'\n'


if __name__=='__main__':
    (HERE/'calendar.svg').write_text(render(records()),encoding='utf-8')
