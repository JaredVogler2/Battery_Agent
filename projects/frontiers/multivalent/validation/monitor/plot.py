"""Original diagram of derived contrasts, independent of article artwork."""
from csv import DictReader
from pathlib import Path

HERE = Path(__file__).resolve().parent


def render():
    with (HERE/'projection.csv').open() as f:
        entries=list(DictReader(f))
    with (HERE/'separation.csv').open() as f:
        checks=list(DictReader(f))
    navy,gray,teal,orange,pale='#153048','#455b72','#00716b','#9c490a','#d0dee7'
    parts=['<svg xmlns="http://www.w3.org/2000/svg" width="1130" height="472" viewBox="0 0 1130 472">',
           '<title>Two ways to challenge an apparent magnesium cathode return</title>',
           '<desc>MgCo2O4 middle-angle diffraction follows the cobalt absorption contrast closely '
           'in two states. For MgCrMnO4 the local separation can disappear at a registration error '
           'of 0.025 angstroms in the Fourier transform.</desc>',
           '<rect width="1130" height="472" fill="white"/>',
           '<g font-family="DejaVu Sans,Arial,sans-serif">']

    def label(x,y,s,color=navy,size=15,anchor='start',bold=False):
        parts.append(f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" fill="{color}" '
                     f'font-size="{size}" font-weight="{700 if bold else 400}">{s}</text>')

    def line(x,y,x1,y1,c=pale,w=1):
        parts.append(f'<path d="M{x:.2f} {y:.2f} L{x1:.2f} {y1:.2f}" stroke="{c}" stroke-width="{w}"/>')

    def point(x,y,c,square=False):
        if square:
            parts.append(f'<rect x="{x-5:.1f}" y="{y-5:.1f}" width="10" height="10" fill="{c}"/>')
        else:
            parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5.5" fill="{c}"/>')

    label(20,35,'Which window tracks the cobalt spectrum?',size=21,bold=True)
    label(20,65,'MgCo₂O₄  ·  position between two measured endpoint signals',gray)
    label(20,94,'0 = pristine    1 = 210 mAh/g discharge',gray)
    line(566,18,566,455)
    label(586,35,'Can local structure expose a mixture?',size=21,bold=True)
    label(586,65,'MgCrMnO₄  ·  minimum separation on the Mn–O flank',gray)
    label(586,94,'Percent of the reference display height',gray)
    for j in range(5):
        x=150+92*j
        label(x,156,f'{j/4:g}',gray,14,'middle')
        line(x,165,x,371)
    point(34,125,orange,True)
    label(49,130,'120 mAh/g discharge',orange)
    point(270,125,teal)
    label(285,130,'Subsequent recharge',teal)
    for j,name in enumerate(('Lower XRD','Middle XRD','Upper XRD','Co K-edge')):
        y=193+52*j
        label(20,y+5,name)
        for entry,dy,c in ((entries[j],-8,orange),(entries[j+4],8,teal)):
            x=150+368*float(entry['projection'])
            point(x,y+dy,c,dy<0)
            label(x+12,y+dy+5,format(float(entry['projection']),'.3f'),c,14)
    for gap in range(0,13,3):
        y=342-gap*16
        line(642,y,1080,y,navy if gap==0 else pale)
        label(627,y+5,f'{gap}%',gray,14,'end')
    last=None
    for j,row in enumerate(checks[:5]):
        error=float(row['limit_A'])
        gap=float(row['stressed_gap_pct'])
        x=654+error*16500
        y=342-16*gap
        if last:
            line(*last,x,y,teal,2)
        point(x,y,teal if gap>0 else orange)
        last=(x,y)
        label(x,370,f'{error:.3f}',gray,14,'middle')
    label(848,401,'Independent offset per spectrum (Å)',gray,15,'middle')
    label(20,418,'The same projection fails on the lower diffraction window.',gray,14)
    label(20,443,'Scores describe how the shape changes between endpoints.',gray,14)
    label(586,430,'A positive gap allows an upper bound on the mixture share.',gray,14)
    label(586,453,'The guarantee disappears when the gap reaches zero.',gray,14)
    return '\n'.join(parts+['</g></svg>',''])


if __name__=='__main__':
    (HERE/'contrasts.svg').write_text(render())
