"""A39–45. Generate the comparison figure from committed tables."""
import csv
from pathlib import Path
from html import escape

ROOT = Path(__file__).resolve().parent
INK,GRAY,GRID,TEAL,GOLD = '#142f42','#455e70','#d3dee4','#00746f','#b54920'


def rows(name):
    with (ROOT.parent.parent/'projects/ageing/results'/(name+'.csv')).open() as f:
        return list(csv.DictReader(f))


def plot():
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1100 790" width="1100" height="790">',
           '<title>Energy and capacity threshold timing in six Samsung cases and voltage reversals in sodium-ion cells</title>',
           '<rect width="100%" height="100%" fill="white"/>']

    def label(x,y,s,size=17,color=INK,anchor='start',bold=False):
        svg.append(f'<text x="{x}" y="{y}" font-family="DejaVu Sans, sans-serif" '
                   f'font-weight="{700 if bold else 400}" font-size="{size}" '
                   f'fill="{color}" text-anchor="{anchor}">{escape(str(s))}</text>')

    def line(x,y,x2,y2,color,width=1):
        svg.append(f'<line x1="{x}" y1="{y}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{width}"/>')

    def dot(x,y,color):
        svg.append(f'<circle cx="{x}" cy="{y}" r="7" fill="{color}"/>')

    label(35,42,'A   First confirmed drop below 80% in Samsung 30T checks',25,bold=True)
    dot(45,77,GOLD)
    label(62,83,'Energy (Wh)')
    dot(234,77,TEAL)
    label(251,83,'Charge (Ah)')
    label(865,83,'Under meter errors¹',17,GRAY,bold=True)
    records = [r for r in rows('duque_life') if r['cohort']=='complete'
               and r['meter']=='integral' and r['endpoint']=='right']
    proved = {r['cell'] for r in rows('duque_order') if r['cohort']=='complete' and r['joint']=='True'}
    def x(c):
        return 176+(int(c)-600)*.72
    for i in range(600,1501,150):
        line(x(i),102,x(i),337,GRID)
        label(x(i),363,i,16,GRAY,'middle')
    for j,r in enumerate(sorted(records,key=lambda r:int(r['Wh_cross_cycle']))):
        y = 120+40*j
        a,b = map(int,(r['Wh_cross_cycle'],r['Ah_cross_cycle']))
        label(35,y+6,r['cell'],17,bold=True)
        line(x(a),y,x(b),y,INK,3)
        dot(x(a),y,GOLD)
        dot(x(b),y,TEAL)
        label(x(a)-12,y+6,a,16,GOLD,'end',True)
        label(x(b)+12,y+6,b,16,TEAL,bold=True)
        label(865,y+6,'Wh first' if r['cell'] in proved else 'Tie possible')
    label(500,392,'Recorded cycle label',17,GRAY,'middle')
    label(35,426,'¹ Fixed discharges, ±24 mA and ±2 mV at each sample. A second low check confirms the first.',16,GRAY)
    line(35,451,1060,451,GRID,2)
    label(35,494,'B   Voltage reversals in 760 later sodium-ion checks',25,bold=True)
    label(35,526,'Full mean rises while the mean at equal delivered charge falls. Both repeats must pass.²',17,GRAY)
    right = {r['endpoint']:r for r in rows('sodium_window_agreement')
             if r['arm']=='1' and r['other_arm']=='2' and r['flag']=='robust_1'}
    for j,(key,text) in enumerate((('hold','Including voltage hold'),('cc','To end of constant current'),
                                   ('2.0','Earlier stop at 2.0 V'),('2.5','Earlier stop at 2.5 V'))):
        y = 566+j*45
        n = int(right[key]['both'])
        label(35,y+6,text)
        line(310,y,1010,y,GRID,12)
        line(310,y,310+5*n,y,TEAL,12)
        label(325+5*n,y+6,n,17,INK,bold=True)
    label(35,763,'² Fixed recorded stops, ±1% current gain per trace and ±1 mV per reading. Same 33 serials in all four rows.',16,GRAY)
    (ROOT/'crossings.svg').write_text('\n'.join(svg+['</svg>','']))


if __name__=='__main__':
    plot()
