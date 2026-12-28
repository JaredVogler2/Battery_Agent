"""Derived timing diagram for the stationary counterexample. No source images."""
from rates import HERE, effect, factorial, table


def svg():
    z = effect(*(v.value for v in factorial(table())))
    u, v = z['slow_pct'], z['fast_pct']
    rs, rf = z['slow_rate_pp_h'], z['fast_rate_pp_h']
    x = 70
    t = (v - x) / rf
    debt = x + rs * t
    ink, blue, rust, gray = '#17303d', '#007875', '#b44e21', '#57717e'
    pieces = ['<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="500" viewBox="0 0 1080 500">',
              '<title>Two readings under two different clock assumptions</title>',
              '<desc>Assuming fixed capacities, a common start admits a recovery curve. '
              'If the 70 percent targets coincide, the slower demand exceeds the inferred '
              'inventory before it stops.</desc>',
              '<rect width="1080" height="500" fill="#ffffff"/>',
              '<g font-family="DejaVu Sans, Arial, sans-serif" font-size="15">']

    def text(x0, y0, label, size=15, color=ink, align='start', weight=400):
        pieces.append(f'<text x="{x0:.2f}" y="{y0:.2f}" fill="{color}" '
                      f'text-anchor="{align}" font-weight="{weight}" '
                      f'font-size="{size}">{label}</text>')

    def line(x1, y1, x2, y2, color=ink, width=2, dash='none'):
        pieces.append(f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" '
                      f'y2="{y2:.2f}" stroke="{color}" stroke-width="{width}" '
                      f'stroke-dasharray="{dash}"/>')

    def point(px, py, color):
        pieces.append(f'<circle cx="{px:.2f}" cy="{py:.2f}" r="5.5" fill="{color}"/>')

    text(25, 35, 'Can one rising inventory explain both rates?', 23, weight=700)
    text(25, 63, 'Conditional replay of Zhang et al. Fig. 6a, assuming the capacities stay fixed when start times move.', 16, gray)
    for left, label, color, style in [(25, '0.5 C demand', blue, 'none'),
                                      (220, '1 C demand', rust, 'none'),
                                      (400, 'Example inventory', ink, '7,4')]:
        line(left, 90, left + 35, 90, color, 3, style)
        text(left + 44, 95, label, 15, color)
    text(1040, 95, 'Charge as % of each rate’s reference', 15, gray, 'end')

    def axes(xp, yp, xt, yt, label, heading):
        for y in yt:
            text(xp(xt[0]) - 11, yp(y) + 5, str(y), 14, gray, 'end')
            line(xp(xt[0]), yp(y), xp(xt[-1]), yp(y), '#dae2e4', 1)
        for n in xt:
            text(xp(n), 413, f'{n:g}', 14, gray, 'middle')
        text(xp(xt[0]), 139, heading, 19, weight=700)
        text(xp(xt[0])+214, 438, label, 15, gray, 'middle')

    a = lambda hours: 65 + 430 * hours / 1.6
    b = lambda q: 392 - 2.25 * q
    axes(a, b, [0, 0.4, 0.8, 1.2, 1.6], range(0, 101, 20), 'Hours from start', 'A   Start together')
    line(a(0), b(0), a(u / rs), b(u), blue, 3.5)
    line(a(0), b(0), a(v / rf), b(v), rust, 3.5)
    line(a(0), b(v), a(v / rf), b(v), ink, 3, '7,4')
    line(a(v / rf), b(v), a(u / rs), b(u), ink, 3, '7,4')
    point(a(v / rf), b(v), rust)
    point(a(u / rs), b(u), blue)
    text(a(v / rf)-8, b(v)-9, f'{v:.1f}%', 16, rust, 'end', 700)
    text(a(u / rs), b(u)-11, f'{u:.1f}%', 16, blue, 'end', 700)
    text(65, 476, 'A speed cap of 30 points/h admits this fit.', 16, ink)

    c = lambda hours: 605 + 430 * (hours + 0.3) / 0.6
    d = lambda q: 392 - (q - 30) * 3.75
    axes(c, d, [-0.3, -0.15, 0, 0.15, 0.3], range(30, 91, 15),
         'Hours relative to 70% target', 'B   Align the 70% target times')
    line(c(0), d(30), c(0), d(90), gray, 1.6, '4,4')
    line(c(-0.3), d(x - rs * 0.3), c((u - x) / rs), d(u), blue, 3.5)
    line(c(-0.3), d(x - rf * 0.3), c(t), d(v), rust, 3.5)
    line(c(t), d(v), c(0), d(x), rust, 2.5, '3,3')
    point(c((u - x) / rs), d(u), blue)
    line(c(t), d(v), c(t), d(debt), ink, 2.5)
    point(c(t), d(v), rust)
    point(c(t), d(debt), blue)
    text(c(t) - 10, d(debt) - 12, f'Needs {debt:.1f}%', 16, blue, 'end', 700)
    text(c(0) + 9, d(v) + 20, f'Stops at {v:.1f}%', 16, rust, weight=700)
    text(605, 476, 'The slower trace would already have stopped.', 16, ink)
    return '\n'.join(pieces + ['</g></svg>', ''])


if __name__ == '__main__':
    (HERE / 'timing.svg').write_text(svg())
