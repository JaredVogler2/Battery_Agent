"""Rebuild the held-out error and exploratory margin figure."""
import argparse
from study import HERE, read


def svg():
    navy, teal, rust = '#163557', '#007365', '#af401d'
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="410" '
             'viewBox="0 0 1120 410" role="img" aria-labelledby="title desc">',
             '<title id="title">Transfer of discharge estimates and charge limits</title>',
             '<desc id="desc">History matching with free scale predicts zero conductance. '
             'Window regression starts with a smaller average error, but deteriorates. '
             'In a retrospective floor test all four larger shunts have positive margins '
             'under trapezoids. Only one retains a positive margin under the full envelope.</desc>',
             '<rect width="1120" height="410" fill="#fff"/>',
             '<g font-family="DejaVu Sans, sans-serif" font-size="15">']

    def text(x, y, body, size=15, anchor='start', color=navy, weight=400):
        parts.append(f'<text x="{x}" y="{y}" font-weight="{weight}" fill="{color}" '
                     f'font-size="{size}" text-anchor="{anchor}">{body}</text>')

    def rule(x, y, x1, y1, color='#d6dfe7', width=1):
        parts.append(f'<line x1="{x}" y1="{y}" x2="{x1}" y2="{y1}" '
                     f'stroke="{color}" stroke-width="{width}"/>')

    def mark(x, y, color, square=False):
        if square:
            parts.append(f'<rect x="{x-5}" y="{y-5}" width="10" height="10" fill="{color}"/>')
        else:
            parts.append(f'<circle cx="{x}" cy="{y}" r="5.5" fill="{color}"/>')

    text(28, 35, 'A   Mean absolute error in mS', 20, weight=700)
    text(28, 60, '12 held-out cells, one estimate per prefix and cell')
    text(590, 35, 'B   Margin for a common floor in mAh', 20, weight=700)
    text(590, 60, 'Retrospective, first 20 discharges, four largest shunts')
    rule(554, 24, 554, 386)
    for x, title, color, square in [(52, 'Window regression', teal, False),
                                     (282, 'Free scale', rust, True),
                                     (662, 'Trapezoids', teal, False),
                                     (854, 'Full envelope', rust, True)]:
        mark(x, 92, color, square)
        text(x+14, 97, title, color=color)
    for m in [0,10,20,30]:
        y = 312-6*m
        rule(65, y, 512, y)
        text(53, y+5, m, anchor='end')
    scores = {(r['prefix'], r['method']): float(r['mae'])
              for r in read('scores') if r['marker'] == '3'}
    for i, n in enumerate(['1','5','20','100','all']):
        x = 98+92*i
        text(x, 340, n, anchor='middle')
        for offset, method, color in [(-10,'windows',teal), (10,'free',rust)]:
            m = scores[n, method]
            y = 312 - m*6
            rule(x+offset, 312, x+offset, y, color, 2.5)
            mark(x+offset, y, color, offset > 0)
            if method == 'windows' or i == 0:
                text(x+offset, y-12, f'{m:.1f}', 14, 'middle', color)
    text(288, 377, 'Discharges in prefix', 16, 'middle', weight=700)
    bounds = {(int(r['cell']), r['model']): float(r['room'])
              for r in read('requirements') if r['n'] == '20'}
    for m in [-200, 0, 200, 400]:
        x = 825 + .49*m
        rule(x, 124, x, 312, navy if m == 0 else '#d6dfe7')
        text(x, 340, f'{m}', anchor='middle')
    for i, (cell, label) in enumerate([(59,'10 Ω'),(60,'20 Ω'),(61,'30 Ω'),(62,'50 Ω')]):
        y = 145 + 49*i
        text(646, y+5, label, anchor='end')
        for delta, method, color in [(-7, 'trapezoid', teal), (7, 'box', rust)]:
            m = bounds[cell, method]
            x = 825 + m*.49
            rule(825, y+delta, x, y+delta, color, 2.5)
            mark(x, y+delta, color, delta>0)
            text(x+(10 if m>0 else -10), y+delta+5, f'{m:+.0f}', 14,
                 'start' if m>0 else 'end', color)
    text(854, 377, 'Positive permits strict evidence above 10 mS', 16, 'middle', weight=700)
    return '\n'.join(parts+['</g>', '</svg>', ''])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    path = HERE / 'challenge.svg'
    if parser.parse_args().write:
        path.write_text(svg())
    elif path.read_text() != svg():
        raise ValueError('Figure mismatch')
