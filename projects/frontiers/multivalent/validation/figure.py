"""SVG comparison derived from the stored endpoints and the carrier model."""

from html import escape
import balance as b


def figure():
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1020" height="594" '
           'viewBox="0 0 1020 594" role="img" aria-labelledby="title desc">',
           '<title id="title">How much charge came from MgCl+?</title>',
           '<desc id="desc">Adding chloride brings the estimate within 4 percent of the '
           'first charge in expanded TiS2. The same measurements support a wide range '
           'of carrier fractions. A hypothetical tracer limit narrows the range.</desc>',
           '<rect width="1020" height="594" fill="#f8fafb"/>',
           '<g font-family="Arial,Helvetica,sans-serif" fill="#142e46">']
    def label(x, y, msg, size=18, weight=400, anchor='start', color='#142e46'):
        out.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
                   f'text-anchor="{anchor}" fill="{color}">{escape(msg)}</text>')
    def line(x1, x2, y1, y2, col, width=1):
        out.append(f'<line x1="{x1}" x2="{x2}" y1="{y1}" y2="{y2}" '
                   f'stroke="{col}" stroke-width="{width}"/>')
    def dot(x, y, col):
        out.append(f'<circle cx="{x}" cy="{y}" r="7" fill="{col}"/>')

    a, z = 302, 823
    blue, orange, teal = '#31587d', '#ae4b1b', '#007467'
    label(36, 42, 'Expanded TiS₂    /    First charge, stages 3 to 4', 26, 700)
    label(36, 73, 'Published Mg and Cl data compared with charge read from the voltage profile', 19)
    position = lambda v: a+(z-a)*v/450.
    q = b.branches()['3-4']
    for i in (0, 150, 300, 450):
        line(position(i), position(i), 106, 239, '#d7dee7')
        label(position(i), 259, str(i), 15, anchor='middle')
    label(961, 259, 'mAh/g TiS₂', 16, anchor='end')
    rows = list(b.chloride_balance())[-3:]
    for i, (name, r) in enumerate(zip(('Two electrons per Mg', 'One electron per Mg',
                                       'Count Mg and Cl'), rows)):
        y = 135+42*i
        val = r['assay_mAh_g']
        color = teal if i == 2 else blue
        label(36, y+6, name)
        line(a, position(val), y, y, color, 13)
        label(960, y+6, f'{val:.1f}', 19, 700, 'end', color)
    line(position(q),position(q),106,239,orange,3)
    label(position(q),102,f'Electrical {q:.1f}',16,700,'middle',orange)
    line(36, 977, 281, 281, '#bfd0d9')
    label(36, 318, 'What fraction could MgCl⁺ carry?', 24, 700)
    label(36, 345, 'Two-carrier model with Mg error ±2%, Mg/Cl ±5% and charge ±1%', 18)
    for i in (0, .25, .5, .75, 1):
        pos = a+(z-a)*i
        line(pos, pos, 363, 490, orange if i == .5 else '#d7dee7')
        label(pos, 512, f'{i:.0%}', 15, anchor='middle')
    for i,(name, mode, cap) in enumerate((('Stock liquid only', 'stock', None),
                                          ('Salts can separate', 'free', None),
                                          ('With a tracer limit*', 'free', .04/.9+.01))):
        y=384+42*i
        x, v = [r[0] for r in b.carrier_bounds(mode,.02,.05,.01,cap)]
        color = teal if i==2 else blue
        label(36, y+6, name)
        p, r = a+(z-a)*x, a+(z-a)*v
        line(p, r, y, y, color, 5)
        dot(p, y, color)
        dot(r, y, color)
        label(974, y+6, f'{x:.1%} – {v:.1%}', 17, 700, 'end', color)
    label(36, 548, '* Proposed test only. The third case limits residual Mg to 0.0544 per Ti at discharge.', 17)
    label(36, 574, 'Yoo et al. (2017), Fig. 3a and SI Table 3. Ranges show feasible solutions under assumptions.', 16)
    return '\n'.join(out+['</g></svg>',''])


if __name__ == '__main__':
    (b.ROOT/'charge.svg').write_text(figure())
