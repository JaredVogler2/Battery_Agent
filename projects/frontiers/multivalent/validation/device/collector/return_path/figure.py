"""Original summary figure, SVG with no external resources."""
from math import pi,cos
from pathlib import Path
from html import escape
import argparse,csv,json

HERE=Path(__file__).resolve().parent
INK='#122c43'
GREEN='#007666'
AMBER='#b14c23'
MUTED='#476073'


def build():
    lines=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 545" role="img" aria-labelledby="title desc">',
           '<title id="title">Model inventory and silent spatial error</title>',
           '<desc id="desc">At three percent kinetic contrast a differential law needs less uniform inventory than tied edges. A small spatial bias can defeat the law while leaving every tap unchanged.</desc>',
           '<rect width="1000" height="545" fill="#f7fafb"/>',
           '<g font-family="DejaVu Sans, sans-serif">']
    def add(x,y,label,size=15,color=INK,weight='400',anchor='start'):
        lines.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{weight}" text-anchor="{anchor}">{escape(str(label))}</text>')
    def seg(x,y,X,Y,col=INK,width=1):
        lines.append(f'<line x1="{x}" y1="{y}" x2="{X}" y2="{Y}" stroke="{col}" stroke-width="{width}"/>')
    def circle(x,y,r,col):
        lines.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{col}"/>')
    add(30,40,'Where magnesium returns can matter as much as how much',24,INK,'700')
    add(30,68,'One electrode • 500 fixed draws of 0.9 mAh/cm² • model only',16,MUTED)
    seg(30,86,970,86,'#c5d4df')
    seg(508,103,508,490,'#c5d4df')
    add(30,121,'A   Uniform stock needed',20,INK,'700')
    add(30,150,'Unknown deposition scale, ideal sensing',15,MUTED)
    with (HERE/'schedules.csv').open() as f:
        values={(r['method'],r['case']):float(r['needed_high']) for r in csv.DictReader(f) if r['ratio_bias']=='0'}
    def pos(value):
        return round(190+(value-.9)*480,2)
    for j in range(7):
        x=pos(.9+j*.1)
        seg(x,205,x,411,'#bdcdd8')
        add(x,431,f'{.9+j*.1:.1f}',13,INK,anchor='middle')
    seg(pos(1),205,pos(1),411,INK,2)
    for x,col,l in [(60,AMBER,'−3%'),(160,GREEN,'+3%')]:
        circle(x,180,5,col)
        add(x+12,185,l,15,col,'700')
    add(257,185,'1.0 available',14,INK)
    for i,(key,name) in enumerate([('balanced','Tied edges'),('uncorrected','Ratio alone'),
                                   ('differential','Two signals'),('three_internal','3 internal lines')]):
        y=228+52*i
        add(30,y+6,name,15)
        for c,j,col in [('0.97',-7,AMBER),('1.03',7,GREEN)]:
            x=pos(values[key,'constant_'+c])
            seg(pos(.9),y+j,x,y+j,col,3)
            circle(x,y+j,5,col)
    add(332,457,'mAh/cm²',14,MUTED,anchor='middle')
    add(535,121,'B   Identical voltage readings',20,INK,'700')
    add(535,150,'Hidden signed current, parts per million',15,MUTED)
    for i in range(16):
        y=193
        col='#ffdfcf' if cos(4*pi*(i+.5)/8)>0 else '#ccece4'
        lines.append(f'<rect x="{566+i*24}" y="{y}" width="24" height="144" fill="{col}"/>')
    seg(566,265,950,265,MUTED)
    for i in (0,4,12,16):
        x=566+i*24
        seg(x,180,x,334,MUTED)
        circle(x,180,5,INK)
    add(758,184,'Four taps',13,INK,'700',anchor='middle')
    curve=' '.join(f'{566+j*1.2:.2f},{265-62*cos(8*pi*j/320):.3f}' for j in range(321))
    lines.append(f'<polyline points="{curve}" fill="none" stroke="{INK}" stroke-width="2.4"/>')
    for j,v in enumerate([100,0,-100]):
        add(563,209+62*j,v,12,INK,anchor='end')
    for j in range(5):
        add(566+j*96,357,10*j,13,INK,anchor='middle')
    add(758,378,'Position (mm)',13,MUTED,anchor='middle')
    a=json.loads((HERE/'assay.json').read_text())
    for j,(k,c,title) in enumerate([('certified_abs_null_mAh_cm2',GREEN,'Uniform model bound'),
                                    ('hidden_deficit_contrast_mAh_cm2',AMBER,'With hidden current')]):
        add(535,427+j*27,title,15,c,'700')
        add(955,427+j*27,f'{a[k]:.4f} mAh/cm²',15,c,'700',anchor='end')
    add(535,404,'Draw 200 • orange minus green deficit',14,MUTED)
    seg(30,492,970,492,'#c5d4df')
    add(30,522,'A uses two fixed kinetic contrasts. B tests a separate, spatially biased cell at zero kinetic contrast.',15,MUTED)
    return '\n'.join([*lines,'</g>','</svg>',''])


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--write',action='store_true')
    dest=HERE/'inventory.svg'
    data=build()
    if p.parse_args().write:
        dest.write_text(data)
    elif data!=dest.read_text():
        raise ValueError('changed chart')
