"""A29–A30. Regenerate the figure from the two checked summaries."""
import csv
import math
from pathlib import Path

here = Path(__file__).resolve().parent
base = here.parents[1]/'projects/ageing/results'


def rows(name):
    with (base/('rest_'+name+'_summary.csv')).open() as file:
        return [r for r in csv.DictReader(file) if r['model']=='HAIDI']


timing = {r['reading']:r for r in rows('timing')
          if r['mV']=='1' and r['common_mV']=='0' and r['files']=='all'}
errors = {(r['chamber'],r['method']):float(r['mae_Wh']) for r in rows('transfer')
          if r['sample']=='all' and r['domain']=='nominal'}
navy,teal,rust,gray = '#132f47','#00796f','#ba471c','#485f72'
svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1100 510" role="img">',
       '<title>Voltage timing and remaining energy in HAIDI LFP tests</title>',
       '<desc>Ambiguity grows during the one-hour rest. A forecast at 10 seconds beats '
       'the end voltage in all six chambers, closely tracking the position baseline.</desc>',
       '<rect width="1100" height="510" fill="#fff"/>',
       '<g font-family="DejaVu Sans, sans-serif">']


def text(x,y,value,size=15,color=navy,align='start',weight=400):
    svg.append(f'<text x="{x}" y="{y}" text-anchor="{align}" font-size="{size}" '
               f'font-weight="{weight}" fill="{color}">{value}</text>')


def line(x,y,u,v,c='#d5dfe3',width=1):
    svg.append(f'<path d="M{x:.2f} {y:.2f} L{u:.2f} {v:.2f}" stroke="{c}" stroke-width="{width}"/>')


def dot(x,y,c):
    svg.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="5" fill="{c}" stroke="white"/>')


text(30,38,'HAIDI lithium iron phosphate   /   24 files, 456 pauses',25,weight=700)
text(30,68,'Each pause still lasts one hour. Only the time of the voltage reading changes.',17,gray)
line(30,87,1070,87)
text(30,119,'A    Within-file ambiguity (Wh)',19,weight=700)
text(565,119,'B    Held-file mean absolute error (Wh)',19,weight=700)
for x,label,c in [(44,'Median',teal),(164,'Maximum',rust),(581,'10 s',teal),(683,'End',rust)]:
    if x<500:
        line(x-10,146,x+10,146,c,3)
        dot(x,146,c)
    else:
        line(x-8,146,x+8,146,c,9)
    text(x+17,151,label,15,c)
line(785,146,809,146,navy,3)
text(816,151,'Known position',15)
for step in range(5):
    y = 403-step*55
    for x,value in [(84,f'{.2*step:.1f}'),(633,f'{.05*step:.2f}')]:
        line(x,y,x+422,y)
        text(x-11,y+5,value,14,gray,'end')
times = [1,10,60,300,900,1800,3600]
coords = [84+422*math.log(t)/math.log(3600) for t in times]
for x,label in zip(coords,['1','10','60','300','900','1.8k','3.6k']):
    text(round(x),428,label,13,gray,'middle')
for metric,c in [('worst_Wh',rust),('median_Wh',teal)]:
    ys = [403-275*float(timing['end' if s==3600 else str(s)][metric]) for s in times]
    for i,x in enumerate(coords):
        if i:
            line(coords[i-1],ys[i-1],x,ys[i],c,2.8)
    for x,y in zip(coords,ys):
        dot(x,y,c)
for i,temp in enumerate(('10','20','25','30','35','45')):
    x = 668+70*i
    for shift,method,c in [(-10,'early',teal),(10,'last',rust)]:
        line(x+shift,403,x+shift,403-1100*errors[temp,method],c,17)
    y = 403-1100*errors[temp,'index']
    line(x-22,y,x+22,y,navy,3)
    text(x,428,temp,14,gray,'middle')
text(295,456,'Seconds into pause (log scale)',15,navy,'middle',600)
text(844,456,'Chamber setting (°C)',15,navy,'middle',600)
text(30,491,'A uses ±1 mV independent error. B uses the recorded values and three other files per chamber.  •  Rehm et al. (2025)',14,gray)
svg.append('</g></svg>')
(here/'timing.svg').write_text(chr(10).join(svg)+chr(10))
