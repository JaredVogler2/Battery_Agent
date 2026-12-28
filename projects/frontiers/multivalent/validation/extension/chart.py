"""Draw a compact, original graph of the reanalysis."""
from html import escape
import extension as ex


def svg():
    dark, teal, red, line = '#193753','#00756f','#a74323','#c8d2db'
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="640" '
             'viewBox="0 0 1000 640" role="img" aria-labelledby="title desc">',
             '<title id="title">Magnesium spinel during discharge</title>',
             '<desc id="desc">Near 30 and 33 hours the summed signal is almost the '
             'same, but two sites diverge and the 440 peak moves.</desc>',
             '<rect width="1000" height="640" fill="#fafbfc"/>',
             '<g font-family="Arial,Helvetica,sans-serif">']

    def text(x,y,msg,size=17,weight=400,color=dark,anchor='start'):
        parts.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
                     f'fill="{color}" text-anchor="{anchor}">{escape(msg)}</text>')

    def plot(pts,color,weight=2,dash='none'):
        seq=' '.join(f'{x:.2f},{y:.2f}' for x,y in pts)
        parts.append(f'<polyline fill="none" stroke="{color}" stroke-width="{weight}" '
                     f'stroke-dasharray="{dash}" points="{seq}"/>')

    X = lambda t: 121+43*(t-25)
    A = lambda y: 195-1750*y
    B = lambda y: 434-520*y
    text(37,40,'A nearly unchanged sum hides large changes at two sites',27,700)
    text(37,73,'MgCrMnO₄ at 95 °C    /    Time measured from the start of charging',18)
    text(37,106,'440 peak displacement, degrees of 2θ',19,700)
    text(37,328,'Change in Mg-equivalent signal per formula',19,700)
    for fn,labels in ((A,[.04,.02,0,-.02,-.04]),(B,[.15,.10,.05,0,-.05,-.10,-.15,-.2])):
        for a in labels:
            plot([(X(25),fn(a)),(X(42.5),fn(a))],line,2 if not a else 1)
            text(102,fn(a)+5,f'{a:+.2f}' if a else '0',15,anchor='end')
    for t,tag in ((ex.reversal(),'29.8 h'),(33.,'33 h')):
        for lo,hi in ((120,272),(346,540)):
            plot([(X(t),lo),(X(t),hi)],'#8595a1',1.5,'4 5')
        text(X(t),293,tag,15,700,anchor='middle')

    series=list(ex.compare_scans())
    series=[r for r in series if r['hour']>=25]
    for key,color,dash in (('observed_change_deg',teal,'none'),('bragg_change_deg',dark,'6 4')):
        plot([(X(r['hour']),A(r[key])) for r in series],color,3,dash)
    text(595,103,'Peak edges',17,700,teal)
    text(744,103,'Lattice fit – –',17,700,dark)

    times=[25+.125*i for i in range(141)]
    series=[ex.sites('figure4',t)-ex.sites('figure4',0.) for t in times]
    for which,color,dash in ((0,red,'none'),(1,teal,'none'),(2,dark,'7 4')):
        plot([(X(t),B(v[which] if which<2 else v.sum()))
              for t,v in zip(times,series)],color,3,dash)
    for offset,tag,color in ((.155,'16c',teal),(.03,'Sum',dark),(-.127,'8a',red)):
        text(892,B(offset)+5,tag,17,700,color)
    for t in (25,27.5,30,32.5,35,37.5,40,42.5):
        text(X(t),567,f'{t:g}',16,anchor='middle')
    text(500,590,'Time (h)',17,anchor='middle')
    text(37,620,'Yin et al. (2021), Figs. 3–4. Digitized curves with 16d fixed. The signal can include Mn.',16)
    return '\n'.join(parts+['</g></svg>',''])


if __name__=='__main__':
    (ex.ROOT/'sites.svg').write_text(svg())
