"""F16 deterministic scatter plot of the two primary measurements."""
import argparse
from xml.sax.saxutils import escape
from validation import HERE, records, sample


def svg():
    rows=[r for r in sample('CC811',records()) if r['dose']=='strong']
    out=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1100 562" role="img" aria-labelledby="title desc">',
         '<title id="title">Charge fraction and measured bypass conductance</title>',
         '<desc id="desc">Fifty cycles on ten NCM811 cells with external bypass resistors. The lost fraction ranks cell 1 at 50 mS above cell 32 at 100 mS. Net charge divided by integrated voltage gives 49.5 and 104.1 mS respectively. Mean absolute error is 2.59 mS, with substantial scatter.</desc>',
         '<rect width="1100" height="562" fill="white"/>',
         '<g font-family="DejaVu Sans, sans-serif" fill="#16334a">']
    def label(x,y,t,size=15,anchor='start',weight=400,color='#16334a'):
        out.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" fill="{color}">{escape(t)}</text>')
    def line(x,y,a,b,color='#d9e1e9',width=1):
        out.append(f'<line x1="{x:.2f}" y1="{y:.2f}" x2="{a:.2f}" y2="{b:.2f}" stroke="{color}" stroke-width="{width}"/>')
    label(40,40,'Cycle duration changes what the missing charge means',26,weight=700)
    label(40,71,'10 held-out NCM811 cells   /   5 external bypasses per cell   /   constant-current discharge',17,color='#516678')
    for panel,(field,heading,max_y,step) in enumerate([('loss','A   Charge lost over the cycle (%)',50,10),
                                                      ('balance','B   Net charge / voltage integral (mS)',120,20)]):
        left=75+panel*525
        X=lambda a:left+4.3*a
        Y=lambda a:425-293*a/max_y
        label(left,115,heading,19,weight=700)
        for y in range(0,max_y+1,step):
            line(left,Y(y),X(105),Y(y))
            label(left-12,Y(y)+5,str(y),14,'end')
        line(left,132,left,425,'#738697')
        line(left,425,X(105),425,'#738697')
        for x in [0,10,20,33.33333,50,75,100]:
            line(X(x),425,X(x),431,'#738697')
            label(X(x),449,f'{x:g}' if x!=33.33333 else '33⅓',14,'middle')
        label(X(52.5),476,'Nominal bypass conductance (mS)',15,'middle')
        if panel:
            line(left,Y(0),X(105),Y(105),'#9aaaba',2)
            label(X(61),Y(90),'Equality',14,color='#52677b')
        for r in sorted(rows,key=lambda x:x['cell'] in (1,32)):
            x,y=X(r['truth']),Y(r[field])
            if r['cell']==1:
                out.append(f'<path d="M{x:.2f},{y-7:.2f} l7,13 h-14 z" fill="#b04700" stroke="white" stroke-width="1"/>')
            elif r['cell']==32:
                out.append(f'<rect x="{x-5.5:.2f}" y="{y-5.5:.2f}" width="11" height="11" fill="#004f8a" stroke="white"/>')
            else:
                out.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="4.8" fill="#006f6c" fill-opacity=".58" stroke="white" stroke-width=".6"/>')
    line(40,497,1060,497)
    out.append('<path d="M49,516 l7,13 h-14 z" fill="#b04700"/><rect x="354" y="517" width="11" height="11" fill="#004f8a"/><circle cx="682" cy="523" r="5" fill="#006f6c"/>')
    label(66,529,'Cell 1, nominal 0.5C / 0.5C',16)
    label(375,529,'Cell 32, nominal 2C / 2C',16)
    label(696,529,'Other policies, points may overlap',16)
    label(40,552,'F16   •   Cui et al. (2023), DOI 10.5281/zenodo.7703318   •   Derived from recorded currents and voltages',13,color='#53697d')
    return '\n'.join(out+['</g></svg>',''])


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true')
    p=HERE/'measurement.svg'
    if parser.parse_args().write:
        p.write_text(svg())
    elif p.read_text()!=svg():
        raise ValueError('stale figure')
