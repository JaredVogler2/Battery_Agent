"""Regenerate the charge-window comparison from published summary rows."""
import csv
from pathlib import Path
from html import escape

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[1]/'projects/ageing/results'


def data(name):
    with (BASE/f'sodium_rate_{name}.csv').open() as f:
        return list(csv.DictReader(f))


def draw():
    ink,blue,orange,mid,light = '#152f42','#00695f','#ad411b','#576e84','#d8e4e9'
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1160 840" width="1160" height="840" role="img" aria-labelledby="name description">',
           '<title id="name">Voltage differences at equal delivered charge in 33 sodium-ion cells</title>',
           '<desc id="description">Fourteen cells have positive lower bounds and one has a negative upper bound. The latter cell has a charge-counter reversal on its last visit.</desc>',
           '<rect width="1160" height="840" fill="#fff"/><g font-family="DejaVu Sans,sans-serif">']
    def label(x,y,s,size=15,color=ink,bold=False,anchor='start'):
        out.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{700 if bold else 400}" text-anchor="{anchor}">{escape(str(s))}</text>')
    def line(x,y,a,b,col=light,width=1,dash='none'):
        out.append(f'<line x1="{x}" y1="{y}" x2="{a}" y2="{b}" stroke="{col}" stroke-width="{width}" stroke-dasharray="{dash}"/>')
    def dot(x,y,c,r=3):
        out.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>')
    label(35,43,'How much did the voltage gap change as cells aged?',27,ink,True)
    label(35,74,'First to last supported check    /    0.50 Ah per discharge    /    C/20 minus C/2 mean voltage',17,mid)
    line(35,94,1125,94)
    label(35,130,'A    Change by cell (mV)',20,ink,True)
    label(35,155,'Dots are observed changes. Bars allow ±2 mV and ±1% gain.',14,mid)
    line(574,115,574,773)
    rows = sorted((r for r in data('final') if r['cohort']=='primary' and r['width_Ah']=='0.5'
                   and r['offset_mAh']=='0'),key=lambda r:float(r['G_mV']))
    for tick in range(-50,251,50):
        x = 174+1.31*tick
        line(x,193,x,756,mid if tick==0 else light)
        label(x,185,tick,13,mid,False,'middle')
    for i,r in enumerate(rows):
        y = 204+17*i
        l,p,h = [float(r['G_'+s]) for s in ('lo','mV','hi')]
        c = blue if l>0 else orange if h<0 else mid
        label(40,y+4,r['cell'][-3:],13,c,c!=mid)
        line(174+1.31*l,y,174+1.31*h,y,c,1.8)
        dot(174+1.31*p,y,c,3.6)
    label(35,779,'14 clear increases',14,blue,True)
    label(200,779,'18 unresolved',14,mid,True)
    label(367,779,'1 clear decrease',14,orange,True)
    label(605,130,'B    What happened in cell 021?',20,ink,True)
    label(605,155,'Mean voltage gap over the first x Ah (mV)',14,mid)
    traces = data('nearby')
    step = next(float(r['before_Ah']) for r in data('audit') if float(r['back_mAh'] or 0)>1)
    for k in range(0,81,20):
        y = 380-2.25*k
        line(660,y,1090,y)
        label(647,y+5,k,13,mid,False,'end')
    for k in (0,.1,.2,.3,.4,.5):
        label(660+k*860,403,f'{k:.1f}',13,mid,False,'middle')
    for name,c,tag,x in (('7709',mid,'Initial',620),('9386',blue,'Previous',745),('9494',orange,'Last',911)):
        line(x,435,x+26,435,c,3)
        label(x+36,440,tag,14,c,True)
        pts = [(660+860*float(r['width_Ah']),380-2.25*float(r['gap_mV']))
               for r in traces if r['record'].endswith(name+'.txt') and float(r['width_Ah'])<=.5]
        for (u,v),(a,b) in zip(pts,pts[1:]):
            line(u,v,a,b,c,2.2)
        for u,v in pts:
            dot(u,v,c)
    line(660+step*860,187,660+step*860,380,orange,1.4,'4 4')
    label(754,184,'Counter reversal at 0.097 Ah',13,orange,True)
    line(605,470,1124,470)
    label(605,509,'C    How closely must the starts match?',19,ink,True)
    label(605,539,'First shift allowance that can erase the positive mean',14,mid)
    label(605,560,'across all 33 cells (mAh), with the same meter bounds',14,mid)
    limits = data('registration')
    for i,(repeat,title) in enumerate((('first','First C/2 test'),('second','Second C/2 test'),('either','Either test'))):
        r = next(z for z in limits if z['cohort']=='primary' and z['gain']=='0.01'
                 and z['metric']=='G' and z['repeat']==repeat)
        x = float(r['lo_mAh'])
        y = 605+44*i
        label(605,y+5,title,15,ink,i==1)
        line(760,y,760+26*x,y,blue if i==1 else mid,12)
        label(773+26*x,y+5,f'{x:.2f}',15,ink,True)
    label(605,742,'Each trace can skip a different amount of charge.',14,mid)
    label(605,765,'These allowances test sensitivity to assumed errors.',14,mid)
    line(35,795,1125,795)
    label(35,821,'Adapted from Bahrke et al. (2026), TUM, DOI 10.14459/2026mp1840745, CC BY 4.0.   •   Analysis A60–A65',14,mid)
    return '\n'.join(out+['</g></svg>',''])


if __name__=='__main__':
    (HERE/'sodium-gaps.svg').write_text(draw())
