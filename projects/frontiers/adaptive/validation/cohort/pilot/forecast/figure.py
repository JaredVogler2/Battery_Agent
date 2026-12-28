"""Draw a vector figure of the discrete clock constraints and the time split."""
import argparse
import csv
from pathlib import Path

from archive import T,HERE,curves
from coin import load,U

INK,GRAY,TEAL,RED,LINE = '#152b43','#475e73','#08776d','#a83e23','#dae2e7'


def draw():
    svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1150" height="750" viewBox="0 0 1150 750">',
         '<title>When three voltage readings suffice and when they fail</title>',
         '<desc>Four disjoint sets of sampling times are needed for fixed queries in a library of 20 pouch cycles. Later records outgrow the earlier libraries in all three studies.</desc>',
         '<rect width="1150" height="750" fill="white"/>',
         '<g font-family="DejaVu Sans, sans-serif" fill="#152b43">']
    def line(x,y,x2,y2,c=LINE,w=1):
        svg.append(f'<path d="M{x:.2f} {y:.2f} L{x2:.2f} {y2:.2f}" fill="none" stroke="{c}" stroke-width="{w}"/>')
    def txt(x,y,label,size=17,c=INK,align='start',bold=False):
        svg.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{c}" '
                   f'text-anchor="{align}" font-weight="{700 if bold else 400}">{label}</text>')
    def dot(x,y,c,r=4):
        svg.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" fill="{c}"/>')
    def rect(x,y,w,h,c):
        svg.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" fill="{c}"/>')
    txt(32,40,'A    A choice of when to read can save one reading',26,bold=True)
    txt(32,72,'Known pouch library    /    30 s grid    /    ±2 mV per reading    /    91 min warning    /    ±60 s forecast',17,GRAY)
    txt(36,115,'Cycles',16,GRAY,bold=True)
    txt(172,115,'Slots that can distinguish the two cycles',16,GRAY,bold=True)
    txt(844,115,'Eligible times (s)',16,GRAY,bold=True)
    X=lambda t:178+624*t/10600
    with (HERE/'regions.csv').open() as f:
        for j,r in enumerate(csv.DictReader(f)):
            y=147+38*j
            a,b=int(r['first_slot_s']),int(r['last_slot_s'])
            line(172,y,802,y)
            txt(36,y+6,f"{r['i']} and {r['j']}",17)
            for t in range(a,b+1,30):
                line(X(t),y-6,X(t),y+6,TEAL,1.24)
            if a==0:
                dot(X(a),y,TEAL,6)
            txt(844,y+6,(f'{a:,} to {b:,}' if a else 'Start only'),17,TEAL,bold=True)
    for t in (0,1800,3600,5400,7200,9000,10500):
        line(X(t),277,X(t),284,GRAY)
        txt(X(t),304,f'{t:,}',15,GRAY,'middle')
    rect(30,323,1090,52,'#e8f5f1')
    txt(49,356,'Adaptive rule',18,TEAL,bold=True)
    txt(214,356,'Read at 0 and 4,470 s. If the second is ≥2.055 V, read at 4,650 s. Otherwise use 4,800 s.',17)
    txt(32,423,'B    A library of earlier cycles gave no usable forecasts',26,bold=True)
    txt(32,454,'Duration from the start marker to recorded cutoff, in minutes. The shaded band spans the earlier durations.',16,GRAY)
    studies=[('Pouch cell',[r[-1][0]/(60*T) for r in curves().values()])]
    for es,group in load().items():
        studies.append((f'Coin cell   ·   {es} µL/mg',[r[-1][0]/(60*U) for r in group.values()]))
    for j,(name,vals) in enumerate(studies):
        start=32+j*373
        x0=start+54
        cut=len(vals)//2
        lo=int(min(vals)//5)*5
        hi=int(max(vals)//5+1)*5
        x=lambda k:x0+267*k/(len(vals)-1)
        y=lambda v:646-(v-lo)*122/(hi-lo)
        txt(start,493,name,18,INK,bold=True)
        rect(x0,y(max(vals[:cut])),267,y(min(vals[:cut]))-y(max(vals[:cut])),'#dfefed')
        for v in [lo,hi]:
            line(x0,y(v),x0+267,y(v))
            txt(x0-10,y(v)+5,str(v),15,GRAY,'end')
        for k,v in enumerate(vals):
            if k>0:
                line(x(k-1),y(vals[k-1]),x(k),y(v),GRAY,1.5)
        for k,v in enumerate(vals):
            dot(x(k),y(v),TEAL if k<cut else RED,4.3)
        txt(x0,678,f'{cut} earlier',16,TEAL)
        txt(x0+267,678,f'{len(vals)-cut} later',16,RED,'end')
    line(32,700,1118,700)
    txt(32,730,'Derived from Capkova (Zenodo 16527416) and Chien et al. (Zenodo 3514967), CC BY 4.0. Different protocols and scales.',15,GRAY)
    return '\n'.join(svg+['</g>','</svg>',''])


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--write',action='store_true')
    path=HERE/'transfer.svg'
    if p.parse_args().write:
        path.write_text(draw())
    if path.read_text()!=draw():
        raise ValueError('figure changed')
