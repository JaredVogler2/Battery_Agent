"""Rebuild the primary comparisons from two archived summary tables."""
import csv
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parents[1]/'projects/ageing/results'


def read(name):
    with (DATA/f'shared_{name}.csv').open() as stream:
        return [r for r in csv.DictReader(stream) if r['cohort']=='primary']


def figure():
    models = read('models')
    limits = [r for r in read('coefficient') if r['screen']=='True']
    navy,muted,rule = '#172c42','#52657a','#cedeeb'
    blue,rust = '#096768','#ac411f'
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1160" height="630" viewBox="0 0 1160 630" role="img" aria-labelledby="title desc">',
           '<title id="title">Two sensitivities of the shared voltage model</title>',
           '<desc id="desc">Local voltage checks exclude BOOST and CC at half a degree of temperature error. Omitting visits with jumps restores all six histories, with minimum positive coefficients from 3.84 to 25.47 millivolts per kelvin.</desc>',
           '<rect width="1160" height="630" fill="white"/>',
           '<g font-family="DejaVu Sans, sans-serif">']

    def label(x,y,s,size=15,color=navy,bold=False,anchor='start'):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{700 if bold else 400}" fill="{color}" text-anchor="{anchor}">{escape(s)}</text>')

    def line(x,y,a,b,color=rule,width=1,dash='none'):
        svg.append(f'<line x1="{x}" y1="{y}" x2="{a}" y2="{b}" stroke="{color}" stroke-width="{width}" stroke-dasharray="{dash}"/>')

    def dot(x,y,r,color,fill='white'):
        svg.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{color}" stroke-width="2.5"/>')

    label(35,45,'How much temperature correction does the voltage model need?',26,bold=True)
    label(35,77,'Samsung 30T    /    Three discharge rates per visit    /    One coefficient per history',16,muted)
    line(35,97,1125,97)
    label(35,134,'A    Minimum temperature allowance (°C)',20,bold=True)
    label(651,134,'B    Minimum coefficient (mV/K)',20,bold=True)
    label(35,162,'All 282 visits',15,muted)
    label(651,162,'277 visits after the jump screen, at ±0.5 °C',15,muted)
    dot(50,193,5,muted)
    label(66,198,'Separate prefixes',14,muted)
    dot(237,193,5,blue,blue)
    label(251,198,'Linked windows + local checks',14,blue)
    label(651,198,'Common positive coefficient in each surviving fit',14,blue)
    line(620,114,620,535)
    for i in range(6):
        x = 166+82*i
        line(x,243,x,521)
        label(x,233,f'{.2*i:.1f}',14,muted,anchor='middle')
        x = 678+76*i
        line(x,243,x,521)
        label(x,233,str(5*i),14,muted,anchor='middle')
    line(371,244,371,527,rust,1.5,'5 4')
    label(371,548,'0.5 °C test',14,rust,True,'middle')
    for i,r in enumerate(limits):
        y = 267+47*i
        cell = r['cell']
        pair = [z for z in models if z['cell']==cell and z['mode']=='combined']
        a,b = [min(float(z[k]) for z in pair) for k in ('baseline_C','required_C')]
        x1,x2 = 166+410*a,166+410*b
        color = rust if b>.5 else blue
        label(35,y+6,cell,16,bold=True)
        line(x1,y,x2,y,muted,2)
        dot(x1,y,8,muted)
        dot(x2,y,4.5,color,color)
        label(x2+(47 if .38<b<.47 else 15),y+5,f'{b:.3f}',14,color,True)
        g = float(r['common_mV_K'])
        x = 678+15.2*g
        line(678,y,x,y,blue,9)
        label(x+10,y+5,f'{g:.2f}',14,blue,True)
    line(35,564,1125,564)
    label(35,591,'A   Each marker uses the better of the two coefficient signs. Values to the right of the dashed line exclude the model.',14,muted)
    label(35,614,'B   The sensitivity check omits a visit if any of its three traces has an adjacent temperature change above 2 °C in magnitude.',14,muted)
    return '\n'.join(svg+['</g>','</svg>',''])


if __name__=='__main__':
    (HERE/'thresholds.svg').write_text(figure())
