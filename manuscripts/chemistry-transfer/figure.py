"""A26. Same recorded voltage at two different remaining energies."""
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULTS = HERE.parents[1]/'projects/ageing/results'
with (RESULTS/'chemistry_inputs.csv').open() as f:
    rows = [r for r in csv.DictReader(f) if r['cell']=='024' and r['model']=='HAIDI'
            and r['rate']=='1C' and r['chamber']=='20' and 3<=int(r['pulse'])<=8]
if len(rows)!=6 or rows[0]['last_V']!=rows[-1]['last_V']:
    raise ValueError('review A26 illustration')
gap = float(rows[0]['actual'])-float(rows[-1]['actual'])
svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="494" viewBox="0 0 1000 494">',
       '<title>Equal voltage on pulses 3 and 8 despite different energy remaining</title>',
       '<desc>In HAIDI 024 at 20 °C, both pulses began at 3.326214 volts. '
       'The available energy declined from 5.359 to 3.868 watt hours.</desc>',
       '<rect width="100%" height="100%" fill="#fff"/>',
       '<g font-family="DejaVu Sans,sans-serif" fill="#172d46">']


def text(x, y, label, size=16, anchor='start', weight=400, color='#172d46'):
    svg.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" '
               f'font-weight="{weight}" fill="{color}">{label}</text>')


text(32, 42, 'The same recorded voltage, 1.49 Wh less energy', 27, weight=700)
text(32, 76, 'HAIDI LFP 024   ·   20 °C chamber   ·   Readings after one hour at rest before each 1C pulse', 17)
for k, name, ticks, color in [
        ('last_V','Rested voltage (mV)',[3326.,3326.2,3326.4,3326.6,3326.8],'#235e93'),
        ('actual','Remaining energy (Wh)',[3.5,4.,4.5,5.,5.5],'#087464')]:
    left = 120 if k=='last_V' else 595
    right = left+348
    text(left, 124, name, 19, weight=700)
    def y(v):
        return round(356 - 197*(v-ticks[0])/(ticks[-1]-ticks[0]), 2)
    for t in ticks:
        text(left-13, y(t)+5, f'{t:.1f}',15,'end')
        svg.append(f'<path d="M{left} {y(t)}H{right}" stroke="#c6d3dd"/>')
    pts = []
    for i,r in enumerate(rows):
        v = float(r[k])*(1000 if k=='last_V' else 1)
        x = round(left+i*(right-left)/5,2)
        pts.append((x,y(v)))
        text(x,383,r['pulse'],16,'middle')
    if k=='last_V':
        svg.append(f'<path d="M{left} {pts[0][1]}H{right}" stroke="#a14529" '
                   'stroke-dasharray="6 4" stroke-width="1.8"/>')
        text((left+right)/2,pts[0][1]+24,'3326.214 mV at both ends',16,'middle',700,'#a14529')
    else:
        for i,dy in [(0,5),(-1,-17)]:
            x,yy = pts[i]
            text(x+(15 if not i else 0),yy+dy,f"{float(rows[i][k]):.3f}",16,
                 'start' if not i else 'middle',700,'#a14529')
    points = ' '.join(f'{x},{yy}' for x,yy in pts)
    svg.append(f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="3.5"/>')
    for i,(x,yy) in enumerate(pts):
        fill = '#a14529' if i in (0,5) else color
        svg.append(f'<circle cx="{x}" cy="{yy}" r="6.7" fill="{fill}" stroke="white" stroke-width="2"/>')
    text((left+right)/2,412,'Upcoming pulse',16,'middle')

svg.append('<rect x="28" y="437" width="944" height="43" rx="5" fill="#f0f5f8"/>')
text(500,465,f'The smallest possible worst error at this voltage is about {gap/2:.3f} Wh.',
     17,'middle',700)
svg.append('</g></svg>')
(HERE/'plateau.svg').write_text('\n'.join(svg)+'\n')
