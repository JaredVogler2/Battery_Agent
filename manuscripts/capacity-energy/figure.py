"""A38 · Mean-voltage trajectories and reversal counts."""
from collections import defaultdict
import csv
from pathlib import Path
from statistics import mean

here = Path(__file__).resolve().parent
base = here.parents[1]/'projects/ageing/results'


def table(name):
    with (base/f'a123_capacity_window_{name}.csv').open() as f:
        return list(csv.DictReader(f))


series = defaultdict(list)
for r in table('cases'):
    if r['cell']=='SN0030':
        series[int(r['cycle'])].append(r)
grid = {(r['gain_pct'],r['mV']):int(r['reversal']) for r in table('robustness') if r['cell']=='all'}

navy,teal,rust,gray = '#122e45','#007564','#ba471c','#486278'
svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1120 548" role="img">',
       '<title>The averaging window changes the sign of voltage drift</title>',
       '<desc>SN0030 full discharge voltage rises at first while a fixed charge comparison falls. '
       'At one percent current gain error and one millivolt uncertainty, 88 of 220 '
       'individual comparisons retain this sign reversal.</desc>',
       '<rect width="1120" height="548" fill="white"/>','<g font-family="DejaVu Sans,sans-serif">']


def text(x,y,label,size=15,c=navy,anchor='start',bold=400):
    svg.append(f'<text x="{x}" y="{y}" fill="{c}" font-size="{size}" '
               f'text-anchor="{anchor}" font-weight="{bold}">{label}</text>')


def line(x,y,u,v,c='#d1dce2',w=1):
    svg.append(f'<path d="M{x:.2f} {y:.2f}L{u:.2f} {v:.2f}" stroke="{c}" stroke-width="{w}"/>')


text(30,40,'A shorter discharge can hide a drop in voltage',27,bold=700)
text(30,70,'Later discharge versus cycle zero, at the same nominal current and cutoff',17,gray)
line(30,91,1090,91)
text(32,127,'A    Change in mean voltage (mV)',19,bold=700)
text(635,127,'B    Reversals that survive error',19,bold=700)
text(635,155,'Individual discharges out of 220, all three cells',15,gray)
for x,label,color in [(42,'Full discharge',rust),(219,'Equal delivered Ah',teal)]:
    line(x,152,x+22,152,color,3)
    text(x+30,157,label,15,color)
xpos = lambda t:84+480*t/13500
ypos = lambda v:240-2.45*v
for v in range(-80,21,20):
    y = ypos(v)
    line(84,y,564,y,gray if v==0 else '#d1dce2',1.5 if v==0 else 1)
    text(70,y+5,str(v),14,gray,'end')
for cycle in (0,3000,6000,9000,11500,13500):
    text(round(xpos(cycle)),480,f'{cycle:,}',13,gray,'middle')
for field,color in [('common_mV',teal),('full_mV',rust)]:
    x0,y0 = xpos(0),ypos(0)
    for t,rs in sorted(series.items()):
        x,y = xpos(t),ypos(mean(float(r[field]) for r in rs))
        line(x0,y0,x,y,color,2)
        svg.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="3.3" fill="{color}"/>')
        x0,y0 = x,y
text(320,505,'SN0030   /   vehicle cycles, mean of A and B',14,navy,'middle',600)
text(899,193,'Voltage allowance per trace',15,navy,'middle',600)
text(662,218,'Current gain',14,gray)
for i,ev in enumerate(('0','1','5')):
    x = 753+102*i
    text(x+50,218,ev+' mV',14,gray,'middle')
    for j,gain in enumerate(('0','0.1','0.5','1','2')):
        y = 230+46*j
        count = grid[gain,ev]
        if i==0:
            text(731,y+27,gain+'%',15,gray,'end')
        svg.append(f'<rect x="{x}" y="{y}" width="99" height="43" fill="{teal}" '
                   f'fill-opacity="{count/120:.4f}"/>')
        text(x+49,y+28,count,17,'white' if count>83 else navy,'middle',700)
text(856,485,'A reversal means the full mean rose while',14,gray,'middle')
text(856,505,'the equal-charge mean fell.',14,gray,'middle')
text(30,537,'Source    Anselma et al. • Borealis v1.1 • CC BY-SA 4.0     /     Illustrated uncertainty ranges are assumptions.',13,gray)
svg.append('</g></svg>')
(here/'windows.svg').write_text(chr(10).join(svg)+chr(10))
