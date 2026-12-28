"""Original diagram from the numerical reanalysis. No embedded source art."""
from pathlib import Path
import physical as p
import pulse


def svg():
    ink = '#192e3b'
    gray = '#58707f'
    cool = '#06777a'
    warm = '#aa4319'
    items = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1120 505" role="img">',
             '<title>Independent tests on lithium-sulfur discharge measurements</title>',
             '<desc>Two pulse schedules at one current contradict a common age clock. '
             'A separate constant-current study fits a common clock only with late acceleration '
             'or sufficient measurement or history mismatch.</desc>',
             '<rect width="1120" height="505" fill="#fcfdfb"/>',
             '<g font-family="DejaVu Sans, sans-serif">']

    def text(x, y, s, color=ink, size=14, bold=False, align='start'):
        weight = 700 if bold else 400
        items.append(f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{align}" fill="{color}" '
                     f'font-size="{size}" font-weight="{weight}">{s}</text>')

    def line(points, color, w=2, dash=''):
        xy = ' '.join(f'{a:.2f},{b:.2f}' for a,b in points)
        items.append(f'<polyline points="{xy}" stroke="{color}" fill="none" stroke-width="{w}" '
                     f'stroke-dasharray="{dash or "none"}" stroke-linejoin="round"/>')

    def dot(x, y, color):
        items.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="4.8" fill="{color}" '
                     'stroke="white" stroke-width="1.4"/>')

    def axes(x, duration, top, ticks, labels, ytitle, xtitle):
        xmap = lambda t: x + 430*float(t)/duration
        ymap = lambda q: 353 - 235*float(q)/top
        text(x, 100, ytitle, gray, 13)
        for t in ticks:
            text(xmap(t), 376, str(t), gray, 13, align='middle')
            line([(xmap(t),118), (xmap(t),353)], '#e8edef', 1)
        for q in labels:
            text(x-9, ymap(q)+4, str(q), gray, 13, align='end')
            line([(x,ymap(q)), (x+430,ymap(q))], '#dce6e7', 1)
        line([(x,118), (x,353), (x+430,353)], gray, 1)
        text(x+215, 399, xtitle, gray, 13, align='middle')
        return xmap, ymap

    text(40, 34, 'A   Same current, different pulse lengths', size=20, bold=True)
    text(40, 60, 'Knap et al.   •   25 °C   •   0.2 C   •   2.05 Ah reference', gray)
    x, y = axes(79, 15, 2.7, [0,3,6,9,12,15], [0,0.5,1,1.5,2,2.5], 'Cumulative discharge (Ah)',
                'Elapsed hours from first pulse')
    for size, pause, color in [('.2',60,warm), ('.05',10,cool)]:
        d = next(u for u in pulse.load() if u.size == p.R(size) and u.pause*60 == pause)
        q = d.pct*p.R('2.05')/100
        t = d.reach(q)
        path = [(x(0),y(0))]
        for n in range(1,d.rests(q)+1):
            z = n*d.size
            path.extend([(x(d.reach(z)),y(z)), (x(d.reach(z)+d.pause),y(z))])
        path.append((x(t),y(q)))
        line(path, color, 2.5)
        dot(*path[-1], color)
    text(95, 146, '0.05 Ah steps, 10 min rests', cool, 14, True)
    text(95, 167, '2.444 Ah in 11.59 h', cool)
    text(488, 279, '0.20 Ah steps, 60 min rests', warm, 14, True, 'end')
    text(488, 300, '2.379 Ah in 14.50 h', warm, 14, False, 'end')
    text(40, 442, 'The shorter pulses reach 2.379 Ah 190 minutes earlier', ink, 15, True)
    text(40, 464, 'and keep going. A single rising inventory forbids that.', gray)
    line([(550,25), (550,475)], '#cddbdc', 1)

    text(582, 34, 'B   Same first discharge, different readouts', size=20, bold=True)
    text(582, 60, 'T. Zhang et al.   •   30 °C   •   after a 1 C discharge', gray)
    x, y = axes(637, 400, 1, [0,100,200,300,400], [0,0.2,0.4,0.6,0.8,1],
                'Second discharge (Ah)', 'Minutes from first cutoff to second cutoff')
    data = p.zhang()
    fast = [(x(v.stop*60),y(v.q)) for v in data[:-1]]
    slow = data[-1]
    end = (x(slow.stop*60),y(slow.q))
    lower = y(slow.q - p.diagnosis(data)['gap_floor_Ah'])
    line(fast, cool, 2.5)
    line([fast[-1],end], warm, 2, '5 4')
    line([fast[-1],(end[0],lower)], cool, 2, '5 4')
    for point in fast:
        dot(*point, cool)
    dot(*end, warm)
    text(end[0]-10, end[1]-10, '0.2 C after 300 min', warm, 14, True, 'end')
    text(705, 184, 'Common clock', warm, 14, True)
    text(705, 204, 'requires a faster rise', warm, 13)
    text(806, 287, '1 C tail without acceleration', cool, 14, True)
    text(806, 307, '≤ 0.388 Ah at the slow stop', cool)
    text(582, 442, 'The slow readout gave about 0.859 Ah.', ink, 15, True)
    text(582, 464, 'Dashed lines show possible paths, conditional on matched starts.', gray)
    text(40, 491, 'Published endpoints with calculated timing. No individual pulse or inventory trace was measured here.', gray, 12)
    return '\n'.join(items + ['</g>', '</svg>', ''])


if __name__ == '__main__':
    Path(__file__).with_name('clocks.svg').write_text(svg())
