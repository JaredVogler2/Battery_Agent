"""Reproduce the matched-visit figure from the released A08 forecasts."""
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULTS = HERE.parents[1]/'projects/ageing/results'
with (RESULTS/'sequence_predictions.csv').open() as f:
    records = [r for r in csv.DictReader(f) if r['scenario']=='all' and int(r['visit'])<=8]
last = {r['cell'] for r in records if int(r['visit'])==8}
svg = [
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 950 480" role="img" aria-labelledby="title desc">',
    '<title id="title">The six largest overestimates came from two incomplete histories</title>',
    '<desc id="desc">Signed lookup errors at visits 2 to 8. Cells 078 and 084 stop at visit 6. '
    'Only their errors cross the 0.25 Wh limit. All 22 other histories stay below it.</desc>',
    '<rect width="950" height="480" fill="#fcfcfa"/>',
    '<g font-family="DejaVu Sans, sans-serif" font-size="15" fill="#193349">'
]


def text(x,y,label,attrs=''):
    svg.append(f'<text x="{x}" y="{y}" {attrs}>{label}</text>')


def line(x,y,x2,y2,color,width=1):
    svg.append(f'<path d="M{x},{y} L{x2},{y2}" stroke="{color}" stroke-width="{width}"/>')


def pos(y):
    return round(295-545*y,2)


text(35,37,'Only two cells crossed the overestimate limit', 'font-size="25" font-weight="bold"')
text(35,65,'Predicted minus measured energy before recharge (Wh)')
for e in [-.2,-.1,0,.1,.2,.25,.3]:
    y = pos(e)
    line(90,y,732,y,'#a77826' if e==.25 else '#8396a2' if e==0 else '#d8e0e3')
    text(77,y+5,f'{e:.2f}', 'text-anchor="end"')
text(744,pos(.25)+5,'Screening limit','fill="#895c12"')
for c in sorted({r['cell'] for r in records},key=lambda c:(c not in last,c)):
    points = [(106+101*(int(r['visit'])-2),pos(float(r['lookup'])-float(r['actual'])))
              for r in records if r['cell']==c]
    color = '#9bafb9' if c in last else '#006d64' if c.endswith('078') else '#af4021'
    width = 1.5 if c in last else 3
    coords = ' '.join(f'{x},{y}' for x,y in points)
    svg.append(f'<polyline points="{coords}" fill="none" stroke="{color}" stroke-width="{width}"/>')
    for x,y in points:
        svg.append(f'<circle cx="{x}" cy="{y}" r="{width+1}" fill="{color}"/>')
for j in range(7):
    text(106+101*j,430,j+2,'text-anchor="middle"')
text(409,460,'Calendar visit','text-anchor="middle" font-weight="bold"')
for i,(label,color) in enumerate([('Cell 078','#006d64'),('Cell 084','#af4021'),('22 other cells','#9bafb9')]):
    y=238+35*i
    line(750,y,779,y,color,4)
    text(790,y+5,label)
svg.append('</g></svg>')
(HERE/'visits.svg').write_text('\n'.join(svg)+'\n')
