"""Four literature spot checks. No imports of the original analysis code."""
import argparse
import cmath
import csv
import hashlib
import math
import xml.etree.ElementTree as ET
from fractions import Fraction as Q
from itertools import combinations, pairwise
from pathlib import Path
from statistics import mean
from zipfile import ZipFile


def verify(path, expected):
    with open(path, 'rb') as f:
        if hashlib.file_digest(f, 'sha256').hexdigest() != expected:
            raise ValueError(f'Unexpected workbook: {path}')


def optics(path):
    """Solve the two complex cancellation equations by rational elimination."""
    import xlrd
    verify(path, '65f06b9412c54ffc7e993bdbff192d108916930e77ce82456a140f11ca445e6b')
    sheet = xlrd.open_workbook(path, on_demand=True).sheet_by_name('Supplementary Figure19')
    fs = sheet.col_values(2, 1)
    assert len(fs) == 16 and fs == sheet.col_values(5, 1)
    data = [sheet.col_values(j, 1) for j in (3, 6)]
    t = list(map(Q, ('.093188', '.245529', '.591043', '2.19771')))
    rx = Q('7.21410')
    shift = rx * 15/19
    a = []
    for f in (Q(1, 5), Q(2, 5)):
        a.append([v/(v*v+f*f) for v in t] + [shift])
        a.append([f/(v*v+f*f) for v in t] + [Q(0)])
    for i in range(4):
        a[i] = [v/a[i][i] for v in a[i]]
        for j in range(4):
            if j != i:
                a[j] = [v-a[j][i]*u for u, v in zip(a[i], a[j])]
    solutions = []
    for r, x, sign in [(5, rx, -1), (20, rx-shift, 1)]:
        modes = [(float(v), abs(float(row[-1]))) for v, row in zip(t, a) if sign*row[-1] > 0]
        assert len(modes) == 2
        solutions.append((r, float(x), modes, (1.044390, 1.050494)))
    solutions.append((20, 2.783720254132, [(.628830119021, 6.216974677665)],
                      (.985767625355, 1.256906363871)))
    responses = []
    for r, x, modes, gains in solutions:
        def h(arm, f):
            s = 1j*f
            return gains[arm]/(1+s*(x*r**arm+sum(w/(t+s) for t, w in modes)))
        err = max(abs(abs(h(j, f))-v/max(col)) for j, col in enumerate(data)
                  for f, v in zip(fs, col))
        assert err <= .05
        print(f'C73/75 {r}x, {len(modes)} modes: {100*err:.9f}% peak error')
        responses.append([h(j, f) for f in (.2, .4) for j in (0, 1)])
    assert max(map(abs, (x-y for x, y in zip(*responses[:2])))) < 1e-13
    print('C73 shared lag gaps (deg):', [math.degrees(cmath.phase(x/y))
                                        for x, y in zip(responses[0][::2], responses[0][1::2])])


def rates(path):
    """Rescan squared-diameter jumps. Weights and contrast forms are from C61."""
    import openpyxl
    verify(path, '425f649f8aedf8b31b41b349989284c5884e36a7662838056ac4aa32be286f24')
    book = openpyxl.load_workbook(path, read_only=True, data_only=True)
    hist, cells = (list(book[f'Supplementary Fig. {n}'].values)[2:] for n in (17, 23))
    book.close()
    assert len(hist) == 100 and len(cells) == 70 and all(r[0] == r[3] for r in hist)
    a, b = ([mean(row[j] for row in cells[i:i+10] for j in range(k, k+10, 2))
             for i in range(0, 70, 10)] for k in (1, 12))
    d = [Q(str(r[0])) for r in hist]
    edges = [d[0]**3/d[1]] + [x*y for x, y in pairwise(d)] + [d[-1]**3/d[-2]]
    # Envelopes in 1/20,000 mass units. The complementary mass must fit too.
    def cdf(j, upper, x):
        v = [round(r[j]*200) for r in hist]
        n = sum(e <= x for e in edges[:-1]) if upper else sum(e < x for e in edges[1:])
        lower = lambda u: sum(max(0, y-1) for y in u)
        higher = lambda u: sum(u)+len(u)
        if upper:
            return min(higher(v[:n]), 20000-lower(v[n:]))/20000
        return max(lower(v[:n]), 20000-higher(v[n:]))/20000
    low = [(cdf(1, True, x), cdf(1, True, x/5), cdf(4, False, x*50/49))
           for e in edges[:-1] for x in (e, 5*e)]
    high = [(cdf(4, True, x), cdf(4, False, 10*x), cdf(1, False, x*7921/10000))
            for x in edges[:-1]]

    def support(r):
        # If max/min active mass per volume is r, upweighting a set by r
        # relative to its complement gives the most its mass can grow.
        def upper(p):
            return r*p/(r*p+1-p)

        def lower(p):
            return p/(p+r*(1-p))

        return (max(.625*upper(i)+.375*upper(j)-lower(k) for i, j, k in low),
                max(upper(i)-.24*lower(j)-.985*lower(k) for i, j, k in high))

    s, t = support(1)
    p, z, x = .625*a[0]+.375*a[1]-640*s, b[5]-.24*b[2], .985*a[5]+640*t
    # Cross the two decreasing/increasing bounds analytically.
    u, v, w = 1.24*b[0]+z, .985*b[0]-1.24*p+z-x, -.985*p-x
    k = (math.sqrt(v*v-4*u*w)-v)/(2*u)
    err = min((p-k*b[0])/(1+k), (k*z-x)/(.985+1.24*k))
    assert .89 <= k <= .98 and 4.3637 < err < 4.3638
    print(f'C61 10C gap {b[5]-a[5]:.5f}, S {s:.8f}, T {t:.8f}, k {k:.8f}, floor {err:.7f} mAh/g')

    def split(r, h):
        s, t = support(r)
        return ((.625*a[0]+.375*a[1]-h*s)/b[0], (.985*a[5]+h*t)/z)

    for h, lower in ((320, 1.0905), (640, 1.0440)):
        lo, hi = 1, 4
        for _ in range(45):
            r = (lo+hi)/2
            left, right = split(r, h)
            if max(.89, right) < min(.98, left):
                lo = r
            else:
                hi = r
        assert lower < lo < lower+.0001
        print(f'C61 active density ratio boundary at H={h}: {lo:.8f}, k limits {split(lo, h)}')


def sodium(path):
    """Cycle-test masses from Qin supplementary Table 14, p. 51, in mg."""
    verify(path, 'c508eb4ecb3bfb0666223d036f25d073aceab8c18e5321cd4c232ee063a6324d')
    with ZipFile(path) as z:
        assert ET.fromstring(z.read('xl/workbook.xml')).find('{*}sheets')[19].get('name') == 'Figure 7e'
        row = ET.fromstring(z.read('xl/worksheets/sheet20.xml')).find('{*}sheetData')[2]
    n, d0, ce0, m, d1, ce1 = [float(c.findtext('{*}v')) for c in row]
    assert n == m == 1
    q0, q1 = 100*d0/ce0, 100*d1/ce1
    dose = (6.83/61.43)*2*96485.33212/(3.6*133.99754)
    net0, net1 = q0-d0, q1-d1
    print(f'M11 dose {dose:.6f}, extra charge {q1-q0:.6f}, extra discharge {d1-d0:.6f} mAh/g NVP')
    for base, scale in [('NVP', 1), ('HC', (59.49/61.43)*(32.30/31.94)), ('cell', 59.49/61.43)]:
        excess = net1-scale*net0-dose
        print(f'First excess net above dose, {base} matched: {excess:.6f} mAh/g treated NVP')
    assert net1-net0 < dose < net1-(59.49/61.43)*(32.30/31.94)*net0
    assert 24.69 < q1-q0-dose < 24.70


def polygon(curve, q):
    """Intersect half planes in (duration, loss) at fixed output. No inverse curve fit."""
    i = sum(p[1] < q for p in curve)
    assert 0 < i < len(curve) and all(p[1] != q for p in curve)
    def slack(t, loss):
        points = curve[:i]+[(t, q, loss)]+curve[i:]
        for (x, y, z), (u, v, w) in pairwise(points):
            yield from (u-x, v-y+w-z, z-w, y*u-v*x)
        for a, b, c in zip(points, points[1:], points[2:]):
            for j, sign in [(1, 1), (2, -1)]:
                yield sign*((b[j]-a[j])*(c[0]-a[0])-(c[j]-a[j])*(b[0]-a[0]))
    lines = [(u-c, v-c, c) for c, u, v in zip(slack(0, 0), slack(1, 0), slack(0, 1))]
    vals = []
    for (a, b, c), (d, e, f) in combinations(lines, 2):
        det = a*e-b*d
        if abs(det) > 1e-12:
            t, loss = (b*f-c*e)/det, (c*d-a*f)/det
            if min(slack(t, loss)) >= -1e-11:
                vals.append(q+loss)
    return min(vals), max(vals)


def stationary():
    source = Path(__file__).resolve().parents[2]/'projects/stationary/results/cycles.csv'
    groups = {}
    with source.open() as f:
        for r in csv.DictReader(f):
            if r['model'] == 'Na_HP':
                t, q, h = (float(r[k]) for k in ('discharge_h', 'output_Wh', 'input_Wh'))
                groups.setdefault((r['repeat'], r['mode'], r['cell']), []).append((t, q, h-q))
    assert len(groups) == 16 and all(len(g) == 5 for g in groups.values())
    bounds = {key: polygon(sorted(curve), 3.365) for key, curve in groups.items()}
    def avg(i, m, end):
        return 1000*mean(v[end] for (j, mode, _), v in bounds.items() if j == i and mode == m)
    h1 = avg('1', 'CC', 1)-avg('1', 'CP', 0)
    l2 = avg('2', 'CC', 0)-avg('2', 'CP', 1)
    critical = min(-h1/(avg('1', 'CC', 1)+avg('1', 'CP', 0)),
                   l2/(avg('2', 'CC', 0)+avg('2', 'CP', 1)))
    assert abs(min(-h1, l2)/2-2.617976998) < 1e-7
    assert .0007485 < critical < .0007486
    print(f'S10 H1 {h1:.6f}, L2 {l2:.6f}, erase {min(-h1,l2)/2:.6f} mWh, scale {critical:.7%}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('niu', 'li', 'qin'):
        parser.add_argument('--'+key, type=Path)
    args = parser.parse_args()
    stationary()
    for path, check in [(args.niu, optics), (args.li, rates), (args.qin, sodium)]:
        if path:
            check(path)
