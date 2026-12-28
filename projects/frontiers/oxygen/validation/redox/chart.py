"""Generate an original comparison chart from summary metrics."""
from xml.sax.saxutils import escape
from source import HERE,read


def make(write=False):
    lines=['<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="448" viewBox="0 0 1080 448">',
           '<title>Two tests of first discharge energy in Li-rich solid half cells</title>',
           '<rect width="1080" height="448" fill="#ffffff"/>',
           '<g font-family="DejaVu Sans,Arial,sans-serif" fill="#102a43">']
    def label(x,y,msg,sz=14,align='start',weight='normal'):
        lines.append(f'<text x="{x}" y="{y}" font-size="{sz}" font-weight="{weight}" text-anchor="{align}">{escape(msg)}</text>')
    def line(x,y,a,b,c,w=1):
        lines.append(f'<path d="M{x:.2f},{y:.2f} L{a:.2f},{b:.2f}" stroke="{c}" stroke-width="{w}"/>')
    def mark(x,y,a,b,color):
        line(a,y,b,y,color,3)
        for p in [a,b]:
            line(p,y-6,p,y+6,color,2)
        lines.append(f'<circle cx="{x:.2f}" cy="{y}" r="6.5" fill="{color}" stroke="white" stroke-width="1.2"/>')
    def grid(trans,ticks):
        for v in ticks:
            x=trans(v)
            line(x,106,x,342,'#a6bacb' if v==0 else '#dfebf2',2 if v==0 else 1)
            label(round(x),363,str(v),13,'middle')
    label(24,32,"A   Effect of washing after different pretreatments",18,weight='bold')
    label(24,60,"Ying et al.  •  2.2–4.6 V  •  40 mA/g",15)
    label(24,86,"Washed minus unwashed (Wh/kg of active powder)",14)
    line(538,18,538,410,'#c6d5de')
    x=lambda v:140+(v+300)*.485
    grid(x,[-200,0,200,400])
    for r in read('wash_effect.csv'):
        if r['x_allowance']!='5.00000000' or r['omit_hidden']!='1' or r['series']=='controls':
            continue
        key=r['series']
        y,title={'plain':(148,'Plain oxide'),'coated':(221,'W + heat'),
                 'interaction':(294,'Difference')}[key]
        label(24,y+4,title)
        mark(x(float(r['dE'])),y,x(float(r['dE_min'])),x(float(r['dE_max'])),
             '#086e74' if key!='plain' else '#ac3e19')
        label(round(x(float(r['dE']))),y-14,f"{float(r['dE']):+.1f}",14,'middle','bold')
    label(24,393,"Monotone bounds with ±5 px horizontal and ±2.5 px vertical",13)
    label(24,412,"allowances. Hidden sections of the middle trace omitted.",13)
    label(560,32,"B   Effect of reducing the thiourea dose",18,weight='bold')
    label(560,60,"Jin et al.  •  charged to 4.6 V  •  nominal 25 mA/g",15)
    label(560,86,"1% minus 2% (Wh/kg) at each discharge stop vs Li",14)
    x=lambda v:652+(v+30)*5.35
    grid(x,[-30,-20,-10,0,10,20,30,40])
    for r in read('stress.csv'):
        if float(r['ref_subtract_V']) or float(r['offset_allowance_V'])!=.005:
            continue
        stops=[2.5,3.,3.3,3.5,3.65,3.8,4.,4.3]
        v=float(r['stop_vsLi_V'])
        if v in stops:
            y=122+29*stops.index(v)
            label(560,y+4,f"{v:.2f} V")
            lo,hi=float(r['low_with_scale_Whkg']),float(r['high_with_scale_Whkg'])
            mark(x(float(r['gap_1minus2_Whkg'])),y,x(lo),x(hi),
                 '#086e74' if lo>0 else '#ac3e19' if hi<0 else '#546e82')
    label(560,393,"Independent ±5 mV and ±1% scale sensitivity. Grey intervals",13)
    label(560,412,"cross zero. Neither panel estimates between-cell uncertainty.",13)
    lines.extend(['</g>','</svg>',''])
    svg='\n'.join(lines)
    file=HERE/'energy.svg'
    if write:
        file.write_text(svg)
    elif file.read_text()!=svg:
        raise ValueError('chart mismatch')


if __name__=='__main__':
    make(True)
