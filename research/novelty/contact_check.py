"""Independent exact replay of C75, C103–105, C107 and new C108 tests.

The scalar expressions are sampled at interpolation nodes only to recover
the FULL Bernstein polynomials, not to infer a sign from a discrete grid.
No charging-analysis code is imported. Run with Python 3.11+.
"""
from argparse import ArgumentParser
from csv import reader
from fractions import Fraction as Q
from functools import cache
from hashlib import file_digest
from math import comb, lcm, prod
from pathlib import Path


AMP = Path(__file__).resolve().parents[2]/'projects/charging/results/contact_band_amplitudes.csv'
H, E = Q(10), Q(1, 20)
# L, maximum relaxation rate (0 = unlimited), alpha, target, beta at each endpoint
CASES = [
    ('0.01', 10, 0, '5.4', '.13', '.184'),
    ('.005', 10, 0, '6.7', '.03', '.04'),
    ('.001', 10, 0, '7.15', '.002', '.002'),
    ('.001', 100, 0, '3.6', '.002', '.002'),
    ('.01', 0, 5, '5.3', '.13', '.18165'),
    ('.001', 0, 3, '7.25', '.002', '.002'),
    ('.001', 0, 4, '7.3', '.002', '.002'),
    ('.001', 0, '2.5', '7.125', '.002', '.002'),
]


def check(condition, label):
    if not condition:
        raise ValueError(label)


def inputs(workbook):
    with AMP.open() as infile:
        rows = list(reader(infile))[1:]
    values = {Q(f): (Q(x), Q(y)) for f, x, y in rows}
    check(len(values) == len(rows) == 16, 'row count')
    if workbook:
        import xlrd
        with workbook.open('rb') as f:
            check(file_digest(f, 'sha256').hexdigest() ==
                  '65f06b9412c54ffc7e993bdbff192d108916930e77ce82456a140f11ca445e6b', 'source')
        sheet = xlrd.open_workbook(str(workbook), on_demand=True).sheet_by_name('Supplementary Figure19')
        check(sheet.nrows == 17, 'rows')
        for j, col in enumerate([2, 5]):
            raw = {Q(str(sheet.cell_value(i, col))): Q(str(sheet.cell_value(i, col+1)))
                   for i in range(1, 17)}
            check({f: y/max(raw.values()) for f, y in raw.items()} ==
                  {f: z[j] for f, z in values.items()}, 'normalized samples')
    return values


def contrast(data):
    # One common reference denominator at 0.02 Hz per arm.
    f, g, p, q = map(Q, ('.8', '1.99566085069691', '.02', '.01'))
    a, b, w = map(Q, ('.07367971050745', '.02378362836856', '2.291319689643'))
    ref_x = sum(c*((data[p][0]-E)/(data[k][0]+E))**2 for k, c in [(f, a), (g, b)])
    check(min(data[p]) > E and a*f*f+b*g*g > ref_x*p*p, 'reference/convexity')
    return [(f, a), (g, b), (p, -ref_x), (p, -w), (q, w*((data[q][1]+E)/(data[p][1]-E))**2)]


def sample_matrix(data, z, case, pieces=(False, False), strength_weight=Q(0),
                  at=Q(0), mix=Q(0), probe=Q(100)):
    """Return a univariate and bivariate polynomial at all equally spaced nodes.

    case=None pads the probability in C75 at infinity. The finite-band
    calculations use homogeneous coordinates at infinity for the last node.
    """
    lines = contrast(data)
    freqs = {f for f, _ in lines}
    if case:
        low, top, alpha, target, b0, b1 = map(Q, case)
        check(0 < low < H and target > 1 and min(alpha, strength_weight) >= 0, 'case')
        check(not any(pieces) or top > 0, 'split point')
        check(not strength_weight or at == low or (top and not at), 'strength form')
        check(not mix or (strength_weight and 0 < mix < 1 and not alpha), 'mixed observable')
        freqs |= {low, H}
        if strength_weight and at:
            freqs.add(at)
        if mix:
            freqs.add(probe)
        beta = b1 if z else b0
    else:
        top = Q(0)
    n = 2*len(freqs)+bool(strength_weight)
    v = [f*(z if i < 3 else 1) for i, (f, _) in enumerate(lines)]

    def dot(x, y):
        return sum(d*u*w for (_, d), u, w in zip(lines, x, y))

    c0, curvature = sum(d for _, d in lines), dot(v, v)
    check(c0 < 0 and curvature < 0, 'sign of constant and curvature')

    def node(i, tail):
        # Compactify at 0.1 Hz, using 1/top=0 on the full half-line.
        x = Q(i, n)
        if tail:
            s, r = top, 1-x  # T through infinity
        else:
            s, r = x, 10*(1-x)+(x/top if top else 0)
        scale = prod(s*s+f*f*r*r for f in freqs)
        if case:
            scale *= s+H*r

        def component(f):
            k = f*scale/(s*s+r*r*f*f)
            if case:
                if strength_weight:
                    k *= r
                return k*r*f, k*s
            m = Q('6.2169745')
            return scale+m*r*r*f*k, m*r*s*k

        re, im = zip(*(component(f) for f, _ in lines))
        if case:
            penalty = alpha*(s-top*r) if tail or not top else 0
            hi = (H*H*r+penalty)/(s*s+r*r*H*H)
            lo = low*low*r/(s*s+low*low*r*r)
            ramp = H
            margin = hi-target*lo
            if mix:
                margin += mix*(probe*probe*r/(s*s+r*r*probe*probe)-hi)
            if strength_weight:
                margin = margin*r + strength_weight*(s*s/(s*s+at*at*r*r) if at else int(tail))
                ramp = H*r+3*strength_weight*s/(2*(target-1))
            charge = scale*margin/(target-1)
            slack = -dot(re, [1]*len(lines))-c0*charge/2-beta*ramp*scale/(s+H*r)
        else:
            charge = slack = Q(0)
        # Complete the square by projecting the imaginary observations.
        coef = dot(im, v)/curvature
        residual = [u-coef*w for u, w in zip(im, v)]
        check(dot(residual, v) == 0, 'projection')
        return re, residual, charge, slack

    def cost(first, second):
        a, b, c, d = first
        e, f, g, h = second
        return dot(a, e)+dot(b, f)-c*h-d*g

    left = [node(i, pieces[0]) for i in range(n+1)]
    right = left if pieces[1] == pieces[0] else [node(i, pieces[1]) for i in range(n+1)]
    return [w[-1] for w in left], [[cost(u, v) for u in left] for v in right]


@cache
def inverse(n):
    """Scaled inverse of the degree n Bernstein evaluation matrix."""
    rows = []
    for i in range(n+1):
        rows.append([Q(comb(n, j)*i**j*(n-i)**(n-j), n**n) for j in range(n+1)] +
                    [Q(i == j) for j in range(n+1)])
    for i in range(n+1):
        rows[i] = [v/rows[i][i] for v in rows[i]]
        for j in range(n+1):
            if i != j:
                rows[j] = [v-rows[j][i]*w for v, w in zip(rows[j], rows[i])]
    return integers([r[n+1:] for r in rows])


def integers(rows):
    scale = lcm(*(c.denominator for row in rows for c in row))
    return [[int(c*scale) for c in row] for row in rows]


def coefficients(values):
    """Interpolate on both axes, clearing positive common denominators."""
    def axis(matrix):
        return [[sum(c*x for c, x in zip(row, col)) for col in zip(*matrix)]
                for row in inverse(len(matrix)-1)]
    return axis(list(zip(*axis(integers(values)))))


def subdivide(row):
    # Left/right Bernstein control polygons by exact de Casteljau at x=1/2.
    lo, hi = [], []
    while row:
        lo.append(row[0] << (len(row)-1))
        hi.append(row[-1] << (len(row)-1))
        row = [x+y for x, y in zip(row, row[1:])]
    return lo, hi[::-1]


def positive(box, depth=0):
    if min(map(min, box)) > 0:
        return 1
    check(depth < 84 and min(box[i][j] for i in (0, -1) for j in (0, -1)) > 0,
          'Bernstein sign check failed')
    if len(box) > 1:
        box = list(zip(*box))
    left, right = zip(*(subdivide(row) for row in box))
    return positive(left, depth+1)+positive(right, depth+1)


def witnesses(data):
    shift = 15-Q(39, 19)
    for rx, ratio, gx, gy, t, mass in [
            ('2.783720254132', 20, '.985767625355', '1.256906363871', '.628830119021', '6.216974677665'),
            (15, '3.6', '1.02', '1.14', 1, 0),
            (Q(39, 19), 20, '1.02', '1.14', 10**6, shift*10**6),
            (Q(39, 19), 20, '1.02', '1.14', 10**8, shift*10**8)]:
        rx, ratio, gx, gy, t, mass = map(Q, (rx, ratio, gx, gy, t, mass))
        for f, (x, y) in data.items():
            # |(1+ifR)(t+if)+if*mass|^2 / |t+if|^2
            for r, g, a in [(rx, gx, x), (rx*ratio, gy, y)]:
                h2 = g*g*(t*t+f*f)/((t-r*f*f)**2+f*f*(1+r*t+mass)**2)
                check(max(0, a-E)**2 < h2 < (a+E)**2, 'strict amplitude fit')
        def j(f):
            return 1+mass*f*f/(t*t+f*f)
        low = j(Q('.001'))
        print(f'ratio {float(ratio):4.1f}, t={float(t):.9g}, J ratio={float(j(H)/low):.10f}, '
              f'augmented={float((j(H)+3*mass*t/(t*t+H*H))/low):.10f}')


def tail_example(data):
    # Candidate selected by constrained numerical search. Check the rounded
    # parameters against all 32 observations as exact decimal rationals.
    rx, gx, gy = map(Q, ('2.78136828', '.987047230', '1.25710248'))
    modes = [(Q('.232360274'), Q('1.03556391')), (Q('277.722930'), Q('1517.55835'))]

    def j(f):
        return 1+sum(w*f*f/(f*f+t*t) for t, w in modes)

    for f, (x, y) in data.items():
        common = sum(w*t/(f*f+t*t) for t, w in modes)
        for r, g, a in [(rx, gx, x), (20*rx, gy, y)]:
            h2 = g*g/(j(f)**2+f*f*(r+common)**2)
            e = Q('.04999901')
            check(max(0, a-e)**2 < h2 < (a+e)**2, 'C108 strict amplitude fit')
    jl = j(Q('.001'))
    p = (1+sum(w for t, w in modes))/jl
    d, a, b = (j(f)/jl for f in (10, 100, 500))
    real = sum(w*max(0, t-40)/(t*t+100) for t, w in modes)/jl
    tail = sum(w for t, w in modes if t > 40)/jl
    check(Q('3.9999') < d < 4 and p*jl < 1520 and 100*b >= p, 'C108 example')
    check(d+Q('2.5')*real > Q('7.15') and d+tail/80 > 7, 'C108 tail tests')
    check(d+Q('.008')*(a-d)+Q('.009')*(p-1) > Q('7.15'), 'C108 100 Hz')
    check(d+Q('.012')*(b-d)+Q('.0015')*(p-1) > 7, 'C108 500 Hz')
    print('C108 two modes: P, d, d100, d500, B40/JL, W40/JL',
          *(round(float(v), 9) for v in (p*jl, d, a, b, real, tail)))


def decisions():
    """Worst-case ratios given observed d <= 4, before display rounding."""
    for error in [Q(0), Q('.02')]:
        r = (1-error)/(1+error)
        d = 4/r
        b40, w40 = (Q('7.15')-d)/Q('2.5'), (7-d)*80
        print('reading error, true B40/JL and W40/JL floors', float(error), float(b40), float(w40))
        for f, target, lam, mix in PROBES:
            target, lam, mix = map(Q, (target, lam, mix))
            c = target+lam-(1-mix)*d
            probe_lower = (c-lam*250)/mix
            measured = r*probe_lower
            ratio = measured*H/(4*f)
            check(ratio > 1, 'rising imaginary magnitude under P <= 250')
            print('P <= 250, Hz, true, measured, measured imaginary ratio', f,
                  *(round(float(x), 9) for x in (probe_lower, measured, ratio)))
            if f == 500:
                if not error:
                    check((c-lam*1000)/mix == Q('129.125'), '1000 budget')
                    check((c-lam*1520)/mix == Q('64.125'), '1520 budget')
                frac = c/(mix+lam*100)
                print('1% capture, true and measured d500', float(frac), float(r*frac))


PROBES = [(100, '7.15', '.009', '.008'), (500, '7', '.0015', '.012')]


def certify(data, name, case, split=False, **options):
    for z in [Q(0), Q(1, 20)]:
        counts = []
        pairs = [(False, False), (True, False), (True, True)] if split else [(False, False)]
        for pair in pairs:
            slack, cost = sample_matrix(data, z, case, pair, **options)
            g = positive(coefficients([slack])) if case else 0
            n = positive(coefficients([[-x for x in r] for r in cost]))
            counts.append((g, n))
        print(name, 'z', z, '(positive g, negative N leaves)', *counts)


def verify(data):
    # All three interpolation nodes are positive. A grid check misses the
    # negative value at 1/4 of (x-1/4)^2-1/64. Subdivision must reject it.
    try:
        positive(coefficients([[Q(3, 64), Q(3, 64), Q(35, 64)]]))
    except ValueError:
        pass
    else:
        raise AssertionError('missed interior sign failure')
    certify(data, 'C75', None)
    for case in CASES:
        certify(data, 'C103/104 '+case[3], case)
    witnesses(data)
    for price, target, beta in [('.015', '7.265', '.0015'), ('.01', '6.35', '.002')]:
        certify(data, 'C107 '+target, ('.001', 0, 0, target, '.002', beta),
                strength_weight=Q(price), at=Q('.001'))
    certify(data, 'C108 ramp', ('.001', 40, '2.5', '7.15', '.002', '.002'), split=True)
    certify(data, 'C108 step', ('.001', 40, 0, 7, '.002', '.002'), split=True,
            strength_weight=Q('.0125'))
    for f, target, lam, mix in PROBES:
        certify(data, f'C108 {f} Hz', ('.001', 0, 0, target, '.002', '.002'),
                strength_weight=Q(lam), at=Q('.001'), mix=Q(mix), probe=Q(f))
    tail_example(data)
    decisions()


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--niu', type=Path)
    verify(inputs(parser.parse_args().niu))
