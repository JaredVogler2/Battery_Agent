"""Reproducible figure. Source summaries are computed without external dependencies."""
import argparse
from comparison import HERE
from bounds import audit
from calibration import gains


def render():
    blue, orange, ink, gray = '#137968', '#ba531b', '#142e44', '#506676'
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1060" height="532" viewBox="0 0 1060 532">',
           '<title>When discharge time is informative</title>',
           '<rect width="1060" height="532" fill="#fafaf6"/>',
           '<g font-family="DejaVu Sans, sans-serif">']

    def text(x, y, s, size=15, color=ink, weight=400, anchor='start'):
        svg.append(f'<text x="{x:.2f}" y="{y:.2f}" fill="{color}" font-size="{size}" '
                   f'font-weight="{weight}" text-anchor="{anchor}">{s}</text>')

    def line(x1, y1, x2, y2, color='#dbe1df', width=1):
        svg.append(f'<path d="M{x1:.2f},{y1:.2f} L{x2:.2f},{y2:.2f}" stroke="{color}" '
                   f'stroke-width="{width}" fill="none"/>')

    def point(x, y, color):
        svg.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="4.4" fill="{color}"/>')

    text(38, 38, 'Known ordinary reference', 23, ink, 700)
    text(38, 65, 'NCM811  •  Five stronger bypasses per cell', 15, gray)
    text(575, 38, 'Hidden starting load', 23, ink, 700)
    text(575, 65, 'NCM811  •  Two possible backgrounds per increment', 15, gray)
    line(537, 25, 537, 504)
    for i in range(9):
        x = 85+50*i
        line(x, 113, x, 412)
        text(x, 432, str(i), 13, gray, anchor='middle')
    text(37, 104, 'Cell', 13, gray)
    point(102, 99, blue)
    text(114, 104, '3.50 V marker', 14, blue)
    point(259, 99, orange)
    text(271, 104, 'End of discharge', 14, orange)
    for i, r in enumerate(x for x in gains() if x['group']=='811'):
        y = 122+20*i
        text(60, y+5, r['cell'], 13, gray, anchor='end')
        a, b = 85+50*r['voltage'], 85+50*r['end']
        line(a, y, b, y, gray, 1.5)
        point(a, y, blue)
        point(b, y, orange)
    text(85, 461, 'Mean absolute error (mS)', 15, ink, 700)
    text(38, 497, 'The earlier marker reduces mean error on all 15 cells.', 14, gray)
    data = list(audit())
    for y, d in [(116, 50), (278, 10)]:
        rows = [r for r in data if r['d']==d]
        limit = rows[0]['limit']
        text(579, y-17, f'+{d} mS', 16, ink, 700)
        text(676, y-17, f'Separation limit  {100*limit:.3f}%', 15, blue, 700)
        for k, row in enumerate(sorted(rows, key=lambda r: abs(r['ratio_error']))):
            x = 580+14.6*k
            error = abs(row['ratio_error'])
            color = orange if error >= limit else blue
            line(x, y+91, x, y+91-1000*error, color, 7)
        line(574, y+91, 1010, y+91, gray)
        line(574, y+91-1000*limit, 1010, y+91-1000*limit, ink, 1.2)
        text(579, y+113, f"{sum(abs(r['ratio_error'])>=limit for r in rows)} of 30 reach or exceed the limit", 14, orange)
    text(579, 428, 'Absolute deviation from predicted time ratio', 15, ink, 700)
    text(579, 451, 'Each bar is one pair, sorted from low to high.', 14, gray)
    text(579, 474, 'Both panels on the right use 0–10% scales.', 14, gray)
    text(579, 497, 'The line marks worst-case separation.', 14, gray)
    return '\n'.join(svg+['</g>', '</svg>', ''])


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--write', action='store_true')
    path = HERE/'comparison.svg'
    if p.parse_args().write:
        path.write_text(render())
    elif path.read_text() != render():
        raise ValueError('figure mismatch')
