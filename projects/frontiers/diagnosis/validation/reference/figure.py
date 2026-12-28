"""Make a compact SVG from the Sazhin figure reductions and history model."""
from fractions import Fraction as F
from pathlib import Path
from xml.sax.saxutils import escape
from separation import D, S, TIME, certificate, evaluate

INK, MUTED, LINE = '#15334a', '#496176', '#d4dfe5'
BLUE, ORANGE, TEAL, PURPLE = '#195da3', '#b34914', '#097563', '#7652a2'


def render():
    bits = ['<svg xmlns="http://www.w3.org/2000/svg" width="1150" height="485" viewBox="0 0 1150 485">',
            '<title>Current in one cell and separability in a conditional model</title>',
            '<rect width="1150" height="485" fill="#fff"/>',
            '<g font-family="DejaVu Sans,Arial,sans-serif">']
    def label(x, y, t, size=15, color=INK, anchor='start', weight=400):
        bits.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
                    f'text-anchor="{anchor}" fill="{color}">{escape(t)}</text>')

    def line(x1, y1, x2, y2, color=LINE, width=1):
        bits.append(f'<path d="M{x1:.2f},{y1:.2f} L{x2:.2f},{y2:.2f}" '
                    f'stroke="{color}" stroke-width="{width}"/>')

    label(24, 32, 'A    Reconstructed currents', 21, weight=700)
    label(24, 59, 'One 18650 cell, four tests at a held 4.190 V', 16, MUTED)
    label(24, 93, 'Current (mA)', 14, MUTED)
    x = lambda t: 70 + (t-240)*374/360
    y = lambda a: 115+(5-a)*13
    for a in (-15, -10, -5, 0, 5):
        line(x(240), y(a), x(600), y(a), MUTED if a == 0 else LINE)
        label(56, y(a)+5, str(a).replace('-', '−'), 14, MUTED, 'end')
    for t in range(240, 601, 60):
        line(x(t), y(-15), x(t), y(-15)+5)
        label(x(t), 400, str(t), 14, MUTED, 'middle')
    label(258, 427, 'Window end after hold begins (s)', 15, INK, 'middle')
    for k, desc, color in [('555', '555 Ω', BLUE), ('990', '990 Ω ref.', TEAL),
                           ('3227', '3227 Ω', PURPLE), ('open', 'No shunt', ORANGE)]:
        curr = S[k]['sliding_240_to_600']
        pts = ' '.join(f'{x(t):.1f},{y(float(m)):.1f}' for t, m in zip(TIME, curr))
        bits.append(f'<polyline points="{pts}" stroke="{color}" stroke-width="2.7" fill="none"/>')
        label(455, y(float(curr[-1]))+5, desc, 15, color, weight=700)
    line(560, 19, 560, 430)
    label(585, 32, 'B    If the starting history could change', 21, weight=700)
    label(585, 59, 'Conditional score ranges across the four residual histories', 16, MUTED)
    for pos, color, desc in [(623, ORANGE, 'No added current'), (854, BLUE, 'Plus 1.298 mA')]:
        line(pos, 91, pos+30, 91, color, 9)
        label(pos+39, 96, desc, 15, color)
    scale = lambda z: 616+float(z+1)*147
    optimum = certificate()[0]
    for row, (desc, w) in enumerate([
            ('Best single window', {588: F(1)}),
            ('Two windows, rounded weights', {240: F(-1, 3), 600: F(4, 3)}),
            ('Best rule on 361 window ends', optimum)]):
        _, _, width = evaluate(w)
        gap = float(D-width)
        base = 131+row*89
        label(586, base, desc, 15, weight=700)
        label(1119, base, f'{abs(gap):.2f} mA ' + ('overlap' if gap < 0 else 'gap'),
              15, ORANGE if gap < 0 else TEAL, 'end', 700)
        for v, c, off in [(0, ORANGE, 22), (D, BLUE, 39)]:
            line(scale(v-width/2), base+off, scale(v+width/2), base+off, c, 12)
    line(616, 375, scale(F(5, 2)), 375)
    for i in range(-2, 6):
        tick = F(i, 2)
        line(scale(tick), 375, scale(tick), 380)
        label(scale(tick), 400, f'{float(tick):g}'.replace('-', '−'), 14, MUTED, 'middle')
    label(870, 427, 'Centered score before added read error (mA)', 15, INK, 'middle')
    label(24, 465, 'A uses 60 s medians from Sazhin et al., Fig. 6 (CC BY 4.0). B is a mathematical sensitivity test using the same cell.', 15, MUTED)
    return '\n'.join(bits+['</g></svg>'])+'\n'


if __name__ == '__main__':
    Path(__file__).with_name('reference.svg').write_text(render())
