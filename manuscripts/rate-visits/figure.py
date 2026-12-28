"""Plot A48 and A49 from the matched rate study."""
import csv
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent
COLORS = ('#006963','#943c1e')
INK,MUTED,GRID = '#172f43','#425b6a','#d5dfe3'


def read(suffix):
    with (ROOT.parent.parent/'projects/ageing/results'/('rates_'+suffix+'.csv')).open() as f:
        return list(csv.DictReader(f))


def plot():
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1160" height="600" viewBox="0 0 1160 600">',
           '<title>Meter bounds on energy retention gaps and growth in mean voltage separation</title>',
           '<rect width="100%" height="100%" fill="white"/>']

    def label(x,y,s,size=17,color=INK,anchor='start',bold=False):
        svg.append(f'<text x="{x}" y="{y}" fill="{color}" text-anchor="{anchor}" '
                   f'font-size="{size}" font-weight="{700 if bold else 400}" '
                   f'font-family="DejaVu Sans, sans-serif">{escape(str(s))}</text>')

    def line(x,y,u,v,color=GRID,width=1):
        svg.append(f'<line x1="{x}" y1="{y}" x2="{u}" y2="{v}" stroke="{color}" stroke-width="{width}"/>')

    def point(y,triplet,axis,c):
        a,b,d = map(axis,triplet)
        line(a,y,d,y,c,3)
        for x in (a,d):
            line(x,y-7,x,y+7,c,2)
        svg.append(f'<circle cx="{b}" cy="{y}" r="7" fill="{c}" stroke="white" stroke-width="1.4"/>')

    left = [r for r in read('retention') if r['final']=='True']
    right = {r['cell']:r for r in read('contrast') if r['final']=='True' and
             r['cohort']=='primary' and r['x_Ah']=='1.5'}
    label(28,43,'Samsung 30T  /  Last matched visit in each history',26,bold=True)
    label(28,79,'Each dot compares 0.5C with 2C. The lines show bounds under ±24 mA and ±2 mV per reading.',18,MUTED)
    label(158,132,'A   Energy retention gap',21,COLORS[0],bold=True)
    label(158,160,'0.5C minus 2C, percentage points',16,MUTED)
    label(662,132,'B   Growth in the voltage gap',21,COLORS[1],bold=True)
    label(662,160,'Since the first visit, over the first 1.50 Ah, mV',16,MUTED)
    def gap(x):
        return 171+(float(x)+1)*42
    def growth(x):
        return 680+float(x)*1.84
    for axis,ticks in ((gap,range(-1,9)),(growth,range(0,226,45))):
        for tick in ticks:
            line(axis(tick),184,axis(tick),474,MUTED if not tick else GRID,1.6 if not tick else 1)
            label(axis(tick),501,str(tick).replace('-','−'),16,MUTED,'middle')
    for j,r in enumerate(left):
        y = 209+j*48
        s = right[r['cell']]
        label(28,y+6,r['cell'],17,bold=True)
        point(y,[r[k] for k in ('Wh_lo_pp','Wh_pp','Wh_hi_pp')],gap,COLORS[0])
        point(y,[s[k] for k in ('growth_lo','growth_mV','growth_hi')],growth,COLORS[1])
    line(28,519,1128,519)
    label(28,550,'Energy retention uses the first discharge at each rate as its reference. Three energy intervals include zero.',17)
    label(28,577,'The voltage gap widened in all six histories, including after accounting for uncertainty in delivered charge.',17)
    (ROOT/'rate-gaps.svg').write_text('\n'.join(svg+['</svg>','']))


if __name__=='__main__':
    plot()
