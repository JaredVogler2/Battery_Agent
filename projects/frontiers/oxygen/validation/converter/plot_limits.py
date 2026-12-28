"""Render calculated contrasts from rated capacity and integrated duty, no source curves."""
from csv import DictReader
from pathlib import Path

HERE = Path(__file__).resolve().parent


def plot():
    with (HERE/'rating.csv').open() as f:
        cap = {(r['cycle'], float(r['rating_W'])):float(r['ceiling_pct']) for r in DictReader(f)
               if r['study']=='Song40' and float(r['source_A'])==11.7 and
               float(r['floor_V'])==48 and float(r['cell_bias_mV'])==0}
    with (HERE/'scaled.csv').open() as f:
        diff = {(r['cycle'],r['scenario']):float(r['series_minus_conv_min_Wh'])
                for r in DictReader(f) if r['study']=='Song40'}
    navy,gray,teal,amber,pale = '#12324a','#4a6375','#006e64','#9b4a08','#d0dee7'
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="455" viewBox="0 0 1120 455">',
           '<title>Routing a 40 Ah discharge at 11.7 A</title>',
           '<desc>A 480 W path falls below 95 percent on all four tails. On independent '
           '12 V loads the predicted difference between routes can change sign with a one '
           'percentage point error in conversion efficiency.</desc>',
           '<rect width="1120" height="455" fill="white"/>',
           '<g font-family="DejaVu Sans,Arial,sans-serif">']

    def label(x,y,s,color=navy,size=15,align='start',bold=False):
        svg.append(f'<text x="{x:.1f}" y="{y:.1f}" fill="{color}" text-anchor="{align}" '
                   f'font-size="{size}" font-weight="{700 if bold else 400}">{s}</text>')

    def line(x,y,z,t,color=pale,width=1):
        svg.append(f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{z:.1f}" y2="{t:.1f}" '
                   f'stroke="{color}" stroke-width="{width}"/>')

    def dot(x,y,color):
        svg.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="{color}"/>')

    def diamond(x,y,color):
        svg.append(f'<path d="M{x:.1f} {y-6:.1f} l6 6 -6 6 -6 -6 Z" fill="{color}"/>')

    label(22,32,'One 48 V, 10 A route',size=21,bold=True)
    label(22,59,'Maximum tail energy delivered before other losses',gray)
    line(560,18,560,438)
    label(581,32,'Four independent 12 V routes',size=21,bold=True)
    label(581,59,'Modeled series minus conventional output (Wh)',gray)
    dot(30,89,teal)
    label(46,94,'480 W nominal',teal)
    diamond(220,89,amber)
    label(236,94,'489.6 W optimistic',amber)
    dot(590,89,teal)
    label(606,94,'Map',teal)
    diamond(685,89,amber)
    label(701,94,'Sweep shape',amber)
    line(835,89,861,89,gray,3)
    label(870,94,'±1 percentage point',gray)
    for x0 in (20,581):
        label(x0,132,'Cycle',gray,14)
    for v in range(91,97):
        x=104+(v-91)*80
        color=navy if v==95 else pale
        line(x,145,x,369,color,2 if v==95 else 1)
        label(x,132,str(v)+'%',navy if v==95 else gray,14,'middle',v==95)
    for v in (-4,-2,0,2,4):
        x=848+43*v
        line(x,145,x,369,navy if v==0 else pale,2 if v==0 else 1)
        label(x,132,f'{v:+d}' if v else '0',gray,14,'middle')
    for j,cycle in enumerate(('5','50','150','400')):
        y=172+56*j
        for x0 in (53,614):
            label(x0,y+5,cycle,navy,15,'middle',True)
        a,b = (104+(cap[cycle,r]-91)*80 for r in (480.,489.6))
        line(a,y,b,y,pale,2)
        dot(a,y,teal)
        diamond(b,y,amber)
        label(b+14,y+5,f'{cap[cycle,489.6]:.2f}%',amber,14)
        left,right,base,sweep = (848+43*diff[cycle,s] for s in ('plus1pp','minus1pp','base','sweep_shape'))
        line(left,y,right,y,gray,2)
        for x in (left,right):
            line(x,y-5,x,y+5,gray,2)
        dot(base,y-5,teal)
        diamond(sweep,y+5,amber)
    label(22,399,'The 95% target is out of reach at 11.7 A even with',gray,15)
    label(22,423,'ideal efficiency, no buffer and a +2% voltage allowance.',gray,15)
    label(581,399,'Positive favors the series model. Both designs serve',gray,15)
    label(581,423,'variable loads. The range is an engineering scenario.',gray,15)
    return '\n'.join(svg+['</g></svg>',''])


if __name__ == '__main__':
    (HERE/'limits.svg').write_text(plot())
