"""A18–A20. Compare fixed estimates on matching 1C discharges."""
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[1] / 'projects/ageing/results/rate_change_summary.csv'
with SOURCE.open() as file:
    data = {(int(r['chamber']), r['model']): r for r in csv.DictReader(file)
            if r['subset'] == 'all'}
temps = sorted({t for t, _ in data})
series = [
    ('lookup', 'Calendar lookup', '#80527b', '6 5', 0),
    ('slow', 'C/20 curve', '#b34e15', '', -11),
    ('stair', '0.1C pulses', '#2269aa', '9 4', 9),
    ('extrapolated', 'Two-rate estimate', '#006d5a', '', 4),
]
svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="950" height="516" viewBox="0 0 950 516">',
       '<title>Mean absolute error of remaining energy estimates during 1C discharge</title>',
       '<desc>The two-rate estimate has the lowest mean absolute error at each temperature. '
       'Each group uses the same four cells. The primary comparison covers 20, 30 and 35 °C.</desc>',
       '<rect width="100%" height="100%" fill="white"/>',
       '<g font-family="DejaVu Sans,sans-serif" fill="#19324a">']


def label(x, y, text, size=16, align='start', color='#19324a', weight=400):
    svg.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{align}" '
               f'fill="{color}" font-weight="{weight}">{text}</text>')


def xcoord(t):
    return 90 + (t - 10) * 17


def ycoord(error):
    return round(412 - 1260 * error, 2)


label(30, 37, 'Remaining energy during intermittent 1C discharge', 25, weight=700)
label(30, 67, 'Mean absolute error (Wh)   ·   Four sodium-ion cells weighted equally', 17)
for t in temps:
    x = xcoord(t)
    if data[t, 'extrapolated']['primary'] == 'True':
        svg.append(f'<rect x="{x-22}" y="97" width="44" height="315" fill="#e0efee"/>')
    label(x, 440, str(t), align='middle')
for i in range(6):
    y = ycoord(i * .05)
    label(69, y + 6, f'{i*.05:.2f}', align='end')
    svg.append(f'<path d="M80 {y}H699" stroke="#c1ceda"/>')
for key, name, color, dash, offset in series:
    points = [(xcoord(t), ycoord(float(data[t, key]['mae_Wh']))) for t in temps]
    path = ' '.join(f'{x},{y}' for x, y in points)
    svg.append(f'<polyline points="{path}" stroke="{color}" fill="none" '
               f'stroke-width="3" stroke-dasharray="{dash or "none"}"/>')
    for x, y in points:
        svg.append(f'<circle cx="{x}" cy="{y}" r="5.6" fill="{color}" stroke="white" stroke-width="1.6"/>')
    label(711, points[-1][1]+6+offset, name, 17, color=color, weight=700)
label(90, 488, 'Chamber temperature (°C)', 17, weight=700)
svg.append('<rect x="398" y="471" width="21" height="21" fill="#e0efee"/>')
label(430, 488, 'Primary tests of the two-rate estimate', 16)
svg.append('</g></svg>')
(HERE / 'errors.svg').write_text('\n'.join(svg) + '\n')
