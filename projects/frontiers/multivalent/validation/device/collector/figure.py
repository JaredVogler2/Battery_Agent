"""Original explanatory graphics from the tabulated analytic bounds."""
from html import escape
from math import log10
import argparse
import allocation as a
from study import verify


def draw():
    out=['<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="455" viewBox="0 0 1120 455">',
         '<title>F18 conditional design margins under a contact and a two-outlet stress</title>',
         '<desc>For the nominal materials model opposite edge collection wins on dry mass at balanced outlets. The tapered design wins at ten microvolts of adverse differential drive. The other panel shows how contact resistance erases the taper margin against one-edge controls.</desc>',
         '<rect width="100%" height="100%" fill="#faf9f6"/>',
         '<g font-family="DejaVu Sans, sans-serif" font-size="13" fill="#1d3041">']
    dark='#1d3041'
    teal='#047467'
    red='#aa3b23'
    gray='#dae0e5'
    def line(x,y,x2,y2,stroke=gray,width=1):
        out.append(f'<path d="M{x:.2f} {y:.2f}L{x2:.2f} {y2:.2f}" stroke="{stroke}" stroke-width="{width}"/>')
    def text(x,y,v,size=13,color=dark,bold='normal',anchor='start'):
        out.append(f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" fill="{color}" font-weight="{bold}" text-anchor="{anchor}">{escape(v)}</text>')
    def band(coords,color):
        points=' '.join(f'{x:.2f},{y:.2f}' for x,y in coords)
        out.append(f'<polygon points="{points}" fill="{color}" fill-opacity="0.15" stroke="{color}" stroke-width="1.6"/>')
    text(27,34,'A small margin depends on the electrical boundary',24,bold='bold')
    text(27,58,'Model bounds for 50 prescribed discharges  ·  Mg on BP  ·  99% return  ·  ±1% contrast  ·  5.8 mg CuS/cm²')
    text(30,99,'Opposite outlets versus one tapered collector',17,bold='bold')
    text(30,121,'Dry negative mass (mg/cm²)')
    x=lambda v:86+v*37
    y=lambda v:358-1060*(v-2.64)
    for u in (2.65,2.70,2.75,2.80,2.85):
        line(x(0),y(u),x(12),y(u))
        text(x(0)-9,y(u)+4,f'{u:.2f}',anchor='end')
    for i in range(0,13,2):
        text(x(i),377,str(i),anchor='middle')
    line(x(0),358,x(12),358,dark)
    text(x(6),400,'Adverse difference between the outlets (µV)',anchor='middle')
    data=[r for r in a.imbalance() if r['offset_uV']<=12]
    for lo,hi,color in (('one_lower','one_upper',red),('regular_two_lower','witness_two_upper',teal)):
        band([(x(r['offset_uV']),y(r[lo])) for r in data]+[(x(r['offset_uV']),y(r[hi])) for r in reversed(data)],color)
    text(98,y(2.79),'One edge, tapered lines',13,red,'bold')
    text(240,y(2.686),'Two edges, straight lines',13,teal,'bold')
    text(580,99,'Contact to the electrode can erase the gain',17,bold='bold')
    text(580,121,'Voltage headroom over one-edge controls (mV)')
    x=lambda v:631+439*(log10(v)+1.3)/1.5
    y=lambda v:358-225*(v+.4)/.7
    for v in (-.4,-.2,0.,.2):
        line(x(.05),y(v),x(1.58),y(v),dark if v==0 else gray)
        text(x(.05)-10,y(v)+4,f'{v:.1f}',anchor='end')
    for v in (.05,.1,.2,.5,1.):
        text(x(v),377,str(v),anchor='middle')
    line(x(.05),358,x(1.58),358,dark)
    text(852,400,'Contact resistance (µΩ m², logarithmic)',anchor='middle')
    last=None
    for i in range(101):
        rc=.05*20**(i/100)
        val=a.test(rc=rc*1.e-6)['margin_mV_at_40']
        if last:
            line(*last,x(rc),y(val),teal if val>=0 else red,2.5)
        last=(x(rc),y(val))
    for row in a.transferred():
        if row['use_sheet']==0:
            px=x(row['rc']*1.e6)
            py=y(row['margin_mV_at_40'])
            out.append(f'<circle cx="{px:.2f}" cy="{py:.2f}" r="4" fill="{dark}" stroke="white"/>')
    text(850,170,'Other anodes as contact tests',12,dark,'bold')
    line(824,169,798,182,dark)
    text(625,292,'Loss of sufficient margin',13,red,'bold')
    text(27,437,'Bands bracket model costs under fixed assumptions. Contact tests use Yoo et al. Table 2 with 40 mg/cm² common mass.',12)
    return '\n'.join(out+['</g></svg>',''])


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--write',action='store_true')
    verify({'margin.svg':draw()},p.parse_args().write)
