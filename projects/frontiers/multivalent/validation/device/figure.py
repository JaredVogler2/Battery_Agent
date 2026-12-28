"""Original comparison of calculated quantities using the aggregated source checks."""
import argparse
from account import HERE, tables


def svg():
    data = tables()
    ink='#18344b'
    green='#006c5c'
    red='#a83813'
    parts=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 440" '
           'width="1080" height="440" role="img" aria-labelledby="title desc">',
           '<title id="title">Discharge energy accounting and apparent pouch return</title>',
           '<desc id="desc">Calcium pouch energy per kilogram of COF and magnesium coin '
           'energy per kilogram of electrode materials fall below the published values. '
           'Estimated energy returned in the magnesium pouch also declines.</desc>',
           '<rect width="1080" height="440" fill="#fff"/>',
           '<g font-family="DejaVu Sans, sans-serif">']

    def label(x,y,text,size=15,anchor='start',colour=ink,bold=False):
        parts.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{700 if bold else 400}" '
                     f'fill="{colour}" text-anchor="{anchor}">{text}</text>')

    def bar(x,y,w,h,colour):
        parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{colour}"/>')

    def line(x,y,z,w,col='#d4dfe5',width=1):
        parts.append(f'<line x1="{x}" y1="{y}" x2="{z}" y2="{w}" stroke="{col}" stroke-width="{width}"/>')

    label(28,36,'A   Energy on two mass bases',21,bold=True)
    label(28,65,'Wh/kg of the stated materials at first discharge')
    line(529,20,529,419)
    bar(30,92,16,16,'#9badbd')
    label(55,105,'Reported')
    bar(184,92,16,16,green)
    label(209,105,'Integrated curve')
    ca=data['profiles'][0]['discharge_Wh_kg']
    mg=data['budgets'][0]['limit_Wh_kg']
    for i,(name,published,calc) in enumerate([
            ('Ca pouch   /   positive active COF',499,ca),
            ('Mg coin   /   both electrode coatings',339,mg)]):
        y=156+i*121
        label(30,y,name,16,bold=True)
        for j,v in enumerate([published,calc]):
            x=.79*v
            bar(30,y+14+j*32,x,24,['#9badbd',green][j])
            label(40+x,y+32+j*32,f'{v:.1f}',16)
    label(30,398,'Collectors and electrolyte excluded in panel A.',14)
    label(555,36,'B   Apparent energy return',21,bold=True)
    label(555,65,'Mg pouch, next discharge divided by prior charge')
    for i in range(6):
        x=663+i*6.2*10
        line(x,116,x,343)
        label(x,102,f'{i*10}%',14,'middle')
    for i,group in enumerate(['1-5','1-20','21-40','41-47','48-50']):
        row = next(r for r in data['pouch'] if r['pairs']==group)
        y=135+i*47
        low,high=(100*row[k] for k in ['return_min','return_max'])
        label(645,y+5,group.replace('-','–'),16,'end',bold=True)
        line(663,y,973,y,'#e5ebef')
        a,b=663+6.2*low,663+6.2*high
        line(a,y,b,y,red,6)
        for x in (a,b):
            line(x,y-7,x,y+7,red,2)
        label(b+10,y+5,f'{low:.1f}–{high:.1f}',14,colour=red)
    label(555,375,'Rows show pairs. Ranges vary transition accounting',14)
    label(555,398,'and interpolation. Current direction is inferred.',14)
    return '\n'.join(parts+['</g>', '</svg>', ''])


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--write',action='store_true')
    path=HERE/'device.svg'
    if p.parse_args().write:
        path.write_text(svg())
    elif path.read_text()!=svg():
        raise ValueError('Figure mismatch')
