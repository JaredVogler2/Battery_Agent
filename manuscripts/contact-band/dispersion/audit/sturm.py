"""Independent C109 verifier. Physical rays, Newton interpolation, Sturm counts.

No project imports. Python 3.10+, standard library except optional .xls replay.
"""
from argparse import ArgumentParser
from csv import DictReader
from fractions import Fraction as Q
from hashlib import sha256
import json
from math import factorial, gcd, lcm, prod
from pathlib import Path


HERE = Path(__file__).resolve().parent
DATA = HERE.parents[3] / 'projects/charging/results/contact_band_amplitudes.csv'
WORKBOOK_HASH = '65f06b9412c54ffc7e993bdbff192d108916930e77ce82456a140f11ca445e6b'
E, L, H, REF = Q(1, 20), Q(1, 1000), Q(10), Q(1, 50)
# (arm X or Y, actual frequency in Hz)
AXES = (('X', Q(2, 25)), ('X', Q(1, 5)), ('X', Q(4, 5)), ('Y', Q(1, 100)))
FREQ = tuple(sorted({L, H, REF, *(f for _, f in AXES)}))
N = 2*len(FREQ)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def amplitudes(path=None):
    values = {}
    for r in DictReader(DATA.read_text().splitlines()):
        f = Q(r['frequency_Hz'])
        require(f > 0 and ('X', f) not in values, 'frequency')
        for arm, key in (('X', 'enhanced_over_peak'), ('Y', 'weak_over_peak')):
            values[arm, f] = Q(r[key])
    require(len(values) == 32 and min(values.values()) > 0, 'observations')
    if path:
        import xlrd
        binary = path.read_bytes()
        require(sha256(binary).hexdigest() == WORKBOOK_HASH, 'source hash')
        s = xlrd.open_workbook(file_contents=binary).sheet_by_name('Supplementary Figure19')
        for arm, col, label in (('X', 1, 'Enhanced'), ('Y', 4, 'weak')):
            require(s.cell_value(0, col) == label+' contact', 'arm')
            pairs = [(Q(str(s.cell_value(i, col+1))), Q(str(s.cell_value(i, col+2))))
                     for i in range(1, s.nrows)]
            peak = max(t for f, t in pairs)
            require(len(pairs) == len(set(f for f, _ in pairs)) == 16, 'count')
            for f, t in pairs:
                require(values[arm, f] == t/peak, 'source reading')
    return values


def primitive(p):
    """Ascending coefficients. Divide by positive content only."""
    while p and not p[-1]:
        p.pop()
    g = gcd(*p)
    return [z//g for z in p]


def interpolate(values):
    """Return a positive multiple of P with P(i)=values[i] on integer nodes."""
    n = len(values)-1
    m = lcm(*(v.denominator for v in values))
    differences = [int(v*m) for v in values]
    basis, out = [1], [0]*(n+1)
    for k in range(n+1):
        factor = differences[0]*(factorial(n)//factorial(k))
        for i, w in enumerate(basis):
            out[i] += w*factor
        basis = [a-k*b for a, b in zip([0]+basis, basis+[0])]
        differences = [v-u for u, v in zip(differences, differences[1:])]
    return primitive(out)


def negative_remainder(p, q):
    """Return a positive multiple of -(p mod q) using integer steps."""
    p = p[:]
    while len(p) >= len(q):
        lead = p[-1] if q[-1] > 0 else -p[-1]
        shift = len(p)-len(q)
        p = [x*abs(q[-1]) for x in p]
        for i, y in enumerate(q):
            p[i+shift] -= lead*y
        while p and p[-1] == 0:
            p.pop()
    return primitive([-x for x in p])


def changes(seq):
    signs = [z > 0 for z in seq if z]
    return sum(a != b for a, b in zip(signs, signs[1:]))


def roots(p):
    """Sturm variations at 0 and +infinity. No endpoint zero allowed for p."""
    require(p and p[0] and p[-1], 'endpoint zero')
    q = primitive([k*t for k, t in enumerate(p)][1:])
    left, right = [], []
    while p:
        left.append(p[0])
        right.append(p[-1])
        if not q:
            break
        p, q = q, negative_remainder(p, q)
    return changes(left)-changes(right)


def direction(t):
    return (1-t*t)/(1+t*t), 2*t/(1+t*t)


def dot(u, v):
    return u[0]*v[0]+u[1]*v[1]


def cross(u, v):
    return u[0]*v[1]-u[1]*v[0]


def spectrum(t):
    # A unit mass at rate t. Re F and Im F are common to the two arms.
    values = {f: (f*f/(t*t+f*f), f*t/(t*t+f*f)) for f in FREQ}
    return {(arm, f): val for f, val in values.items() for arm in 'XY'}


def resistance(x, y):
    return {(arm, f): (Q(0), f*r) for f in FREQ for arm, r in [('X', x), ('Y', y)]}


def inequalities(box, prices, data):
    # Derive the secant from its two endpoint conditions, independently
    # of the direct formula. Orientation constraints use determinants.
    forms = []
    for label, value in prices.items():
        weight = Q(value)
        require(weight > 0, 'multiplier')
        if label in ('ratio', 'mass'):
            continue
        axis, rule = label.split('/', 1)
        i = int(axis)
        require(0 <= i < len(AXES), 'axis')
        arm, f = AXES[i]
        a, b = box[i]
        left, right = direction(a), direction(b)
        if rule == 'lower':
            coef = -left[1], left[0]
            forms.append((weight*(1+a*a), coef, arm, f))
        elif rule == 'upper':
            coef = right[1], -right[0]
            forms.append((weight*(1+b*b), coef, arm, f))
        else:
            det = cross(left, right)
            require(det > 0, 'orientation')
            sec = (right[1]-left[1])/det, (left[0]-right[0])/det
            require(dot(sec, left) == dot(sec, right) == 1, 'secant')
            forms.append((weight, sec, arm, f))
            k = (data[arm, REF]-E)/(data[arm, f]+E)
            require(k > 0 and 0 <= Q(rule) <= 1, 'reference')
            forms.append((-weight*k, direction(Q(rule)), arm, REF))
    return forms


def denominator(t):
    return prod(t*t+f*f for f in FREQ)


def check_leaf(box, prices, data, d, bound, mode):
    forms = inequalities(box, prices, data)
    w, h = Q(prices.get('ratio', 0)), Q(prices.get('mass', 0))

    def total(ray, unit_mass=0, blocking=0):
        low, high = ray['X', L][0], ray['X', H][0]
        cap = low if mode == 'normalized' else blocking
        return (w*(d*low-high)+h*(bound*cap-unit_mass)
                +sum(c*dot(z, ray[arm, f]) for c, z, arm, f in forms))

    require(total(resistance(0, 1)) <= 0, 'excess resistance')
    require(total(resistance(1, 20)) <= 0, 'twentyfold resistance')
    require(total(spectrum(Q(0)), 1, 1) < 0, 'blocking')
    # The positive denominator clears each rational single-mode response.
    def polynomial(t):
        return denominator(t)*total(spectrum(t), 1, 0)
    p = interpolate([polynomial(Q(i)) for i in range(N+1)])
    require(p and p[0] < 0 and p[-1] < 0, 'end signs')
    # A separate non-integer evaluation checks the positive scaling.
    t = Q(1, 137)
    require(sum(z*t**k for k, z in enumerate(p))*polynomial(Q(0)) ==
            polynomial(t)*p[0], 'interpolation')
    require(roots(p) == 0, 'positive rate root')
    return len(p)-1


def verify(path, data):
    doc = json.loads(path.read_text())
    d, bound, mode = Q(doc['d']), Q(doc['bound']), doc['mode']
    require(min(d, bound) > 1 and mode in ('normalized', 'absolute'), 'hypothesis')
    volume, count, depth, degrees = Q(0), 0, 0, set()

    def walk(node, box, level):
        nonlocal volume, count, depth
        if isinstance(node, dict):
            degrees.add(check_leaf(box, node, data, d, bound, mode))
            depth = max(depth, level)
            volume += prod(b-a for a, b in box)
            count += 1
            return
        axis, low, high = node
        require(type(axis) is int and 0 <= axis < 4, 'split')
        a, b = box[axis]
        m = (a+b)/2
        for child, segment in ((low, (a, m)), (high, (m, b))):
            refined = list(box)
            refined[axis] = segment
            walk(child, refined, level+1)

    walk(doc['tree'], [(Q(0), Q(1))]*4, 0)
    require(volume == 1, 'partition')
    return d, mode, bound, count, depth, sorted(degrees)


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('trees', type=Path, nargs='*')
    parser.add_argument('--workbook', type=Path)
    args = parser.parse_args()
    table = amplitudes(args.workbook)
    paths = args.trees or sorted(HERE.parent.glob('*.json'))
    require(paths, 'missing certificates')
    for path in paths:
        print(path.name, *verify(path, table), flush=True)
