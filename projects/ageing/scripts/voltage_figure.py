"""Plot visit-nine signed errors on a shared scale. One paired comparison per cell."""
from voltage import table
from audit import ROOT


def main():
    data = [r for r in table('voltage_predictions') if r['cohort']=='visit9']
    data.sort(key=lambda r:(r['storage'],r['suffix'],r['cell']))
    if len({r['cell'] for r in data})!=len(data) or len(data)!=22:
        raise ValueError('unexpected cohort')
    blue, gold, ink = '#006563', '#a3430e', '#172f43'
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 850" role="img" aria-labelledby="t d">',
           '<title id="t">Signed energy errors after a four-hour rest</title>',
           '<desc id="d">A voltage lookup reduces the mean absolute error but beats the assigned charge group on only eleven of twenty-two cells. Large errors for cells 044 and 047 favor the lookup.</desc>',
           '<rect width="960" height="850" fill="white"/>',
           '<g font-family="DejaVu Sans, sans-serif" font-size="15" fill="#172f43">']
    def label(x,y,s,size=15,bold=False,color=ink,anchor='start'):
        out.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" text-anchor="{anchor}" font-weight="{700 if bold else 400}">{s}</text>')
    def loc(value):
        return round(383+500*value,3)
    label(24,37,'Energy prediction errors at the ninth check-up',26,True)
    label(24,68,'Each row is one sodium-ion cell. Positive values overstate available energy.',16)
    label(24,103,'●  Rested voltage lookup',16,True,blue)
    label(296,103,'◆  Mean for assigned charge level',16,True,gold)
    label(24,141,'Storage',14,True)
    label(121,141,'Cell',14,True)
    label(915,103,'Estimate − measured Wh',15,True,ink,'end')
    for i,r in enumerate(data):
        y = 172+i*27+(12 if i>=15 else 0)
        if (int(r['suffix'])//20+(r['storage']=='45'))%2==0:
            out.append(f'<rect x="16" y="{y-13}" width="920" height="27" fill="#edf4f5"/>')
    for tick in range(-1,6):
        x = loc(tick/5)
        color = ink if not tick else '#b5c8cf'
        label(x,141,f'{tick/5:.1f}',14,False,ink,'middle')
        out.append(f'<path d="M{x} 157V765" stroke="{color}" stroke-dasharray="4 3"/>')
    out.append('<path d="M16 570H936" stroke="#869eac"/>')
    for i,r in enumerate(data):
        y = 172+i*27+(12 if i>=15 else 0)
        a,b = [float(r[k])-float(r['actual']) for k in ('lookup','assignment')]
        if min(a,b)<-.34 or max(a,b)>1.08:
            raise ValueError('plot bounds exceeded')
        left,right = loc(a),loc(b)
        if i==0 or any(data[i-1][k]!=r[k] for k in ('storage','suffix')):
            label(24,y+5,f"{r['storage']}°C  {r['suffix']}%",14,True)
        label(121,y+5,r['cell'][-3:],15)
        out.append(f'<g><title>{r["cell"]}, lookup {a:+.4f} Wh, assignment {b:+.4f} Wh</title>')
        out.append(f'<path d="M{left} {y-4} L{right} {y+4}" stroke="#859ca8" stroke-width="1.6"/>')
        out.append(f'<circle cx="{left}" cy="{y-4}" r="5" fill="{blue}"/>')
        out.append(f'<path d="M{right} {y-2} l6 6 -6 6 -6 -6Z" fill="{gold}"/></g>')
    label(24,796,'Mean absolute error was 0.060 Wh for voltage and 0.141 Wh for assigned charge.',16,True)
    label(24,824,'Source  ·  Bahrke et al.  ·  TUM 10.14459/2026mp1840745  ·  Battery Agent A07',14)
    out.append('</g></svg>')
    (ROOT/'voltage.svg').write_text('\n'.join(out)+'\n')


if __name__=='__main__':
    main()
