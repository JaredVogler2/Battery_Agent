"""Geometry-only control for two Li removals at fixed lattice.

No model evaluation. Read the parent CIF geometry and fixed/selected
tabulations, evaluate a scalar periodic Green function and compare contrasts.
"""
from collections import defaultdict
from csv import DictReader, writer
from io import StringIO
from itertools import combinations, product
from math import cos, erfc, exp, fsum, hypot, pi, sqrt
from pathlib import Path
from statistics import mean
import sys

# e^2 / (4 pi epsilon_0) in eV angstrom, and reference permittivities from
# Hoang (2015), p. 4 of arXiv:1412.4688. No fit to the W calculations.
COULOMB, ELECTRONIC, STATIC = 14.399645, 4.75, 17.69
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from crystal import check_cif, expand, lattice


def check(ok, label):
    if not ok:
        raise ValueError(label)


def read(filename):
    with (ROOT/filename).open() as stream:
        return list(DictReader(stream))


def reciprocal(cell):
    (a, _, _), (b, c, _), (d, _, e) = cell
    return a*c*e, ((2*pi/a, -2*pi*b/a/c, -2*pi*d/a/e), (0, 2*pi/c, 0), (0, 0, 2*pi/e))


def xyz(axes, abc):
    x, y, z = abc
    a, b, c = axes
    return tuple(x*i+y*j+z*k for i, j, k in zip(a, b, c))


def indices(n):
    return product(range(-n, n+1), repeat=3)


def kernel(size, alpha, nreal, nrecip, eta=1.):
    atoms = expand(size)
    cell = [(x, y, z/sqrt(eta)) for x, y, z in lattice(size)]
    vol, recip = reciprocal(cell)
    for i, j in product(range(3), repeat=2):
        check(abs(sum(x*y for x, y in zip(cell[i], recip[j]))-2*pi*(i == j)) < 1e-12,
              'reciprocal vectors')
    terms = []
    for triplet in indices(nrecip):
        if any(triplet):
            k = xyz(recip, triplet)
            k2 = sum(v*v for v in k)
            a = 4*pi/vol*exp(-k2/(4*alpha**2))/k2
            if a > 1e-18:
                terms.append((*k, a))
    translations = [xyz(cell, idx) for idx in indices(nreal)]
    seen = {}
    def pair(i, j):
        # Fractional displacement modulo the supercell and inversion symmetry.
        x = tuple(round((u-v)-round(u-v), 8) for u, v in zip(atoms[i-1].frac, atoms[j-1].frac))
        delta = min(x, tuple(-t for t in x))
        if delta in seen:
            return seen[delta]
        u, v, w = xyz(cell, [x-round(x) for x in delta])
        radii = [hypot(x+u, y+v, z+w) for x, y, z in translations]
        real = fsum(erfc(alpha*r)/r for r in radii)
        fourier = fsum(a*cos(x*u+y*v+z*w) for x, y, z, a in terms)
        seen[delta] = (min(radii), (real+fourier-pi/(vol*alpha*alpha))/sqrt(eta))
        return seen[delta]
    return pair


def potentials(size, alpha, nreal, nrecip, eta=1., keep=None):
    g = kernel(size, alpha, nreal, nrecip, eta)
    return {a.index: g(a.index, 1) for a in expand(size) if a.element == 'Li'
            and (keep is None or a.index in keep)}


def ionic(alpha, nr, nk):
    g = kernel(2, alpha, nr, nk)
    atoms = expand()
    q = {a.index: {'Mn':4, 'O':-2, 'Li':1}[a.element] for a in atoms}
    check(sum(q.values()) == 0, 'neutral host')
    # Omit electrostatic self terms, identical for every Li in the same cell.
    phi = {i: fsum(z*g(i, j)[1] for j, z in q.items() if i != j)
           for i, v in q.items() if v == 1}
    for k in ('Li1','Li2','Li3'):
        same = [phi[a.index] for a in atoms if a.site == k]
        check(max(same)-min(same) < 1e-9, 'site symmetry')
    return {(i,j):-phi[i]-phi[j]+g(i,j)[1]-2*(g(i,1)[1]+g(j,1)[1])
            for i,j in combinations(phi,2)}


def get(size, eta=1.):
    a = potentials(size, .30, 4, 9, eta)
    b = potentials(size, .38, 5, 11, eta)
    err = max(abs(a[i][1]-b[i][1]) for i in a)
    check(err < 1e-9, 'summation stability')
    print(f'{size}x per-site kernel sensitivity {err:.2g} per angstrom')
    return b


def fixed(file):
    table = {}
    for row in read(file):
        key = tuple(i for i in (int(row['Li_1']), int(row['Li_2'])) if i)
        check(key not in table, 'duplicate')
        table[key] = tuple(float(row[k]) for k in ['host_eV', 'W_eV'])
    check(len(table) == 529, 'incomplete')
    return table


def shift(table, p):
    x, y = table[p]
    a, b = table[()]
    return (y-b)-(x-a)


def points(green, sites):
    return -2*sum(green[i][1] for i in sites)


def summary(green, table, name, bare):
    pairs = list(combinations(green, 2))
    near = {p for p in pairs if max(green[i][0] for i in p) < 3}
    check(len(near) == 36, 'first shell')
    predictor = {p: points(green, p) for p in pairs}
    actual = {p: shift(table, p) for p in pairs}
    close, far = (27, 28), (31, 32)
    scale = (actual[close]-actual[far])/(predictor[close]-predictor[far])
    host_added = {p: table[p][0]+scale*predictor[p] for p in pairs}
    residual = {p: actual[p]-scale*predictor[p] for p in pairs}
    c = mean(residual.values())
    print(name, 'one contrast fixes eV angstrom scale', round(scale, 6),
          'centered RMS (all pairs)', round(sqrt(mean((v-c)**2 for v in residual.values())), 6))
    def host(k):
        return {p: table[p][0]+k*predictor[p] for p in pairs}
    kmin = max((table[n][0]-table[o][0])/(predictor[o]-predictor[n])
               for n in near for o in set(pairs)-near)
    print(name, 'scale must exceed', round(kmin, 7), 'for top-36 separation')
    for label, score in [('all_formal_charges', bare), ('point_shift', predictor),
                         ('actual_shift', actual), ('host_plus_fit', host_added),
                         ('host_plus_electronic', host(COULOMB/ELECTRONIC)),
                         ('host_plus_static', host(COULOMB/STATIC)),
                         ('actual_W', {p: table[p][1] for p in pairs})]:
        gap = min(score[p] for p in pairs if p not in near)-max(score[p] for p in near)
        counts = defaultdict(list)
        for p in pairs:
            counts[sum(green[i][0] < 3 for i in p)].append(score[p])
        sep = min(counts[0])-max(counts[1])
        winners = sorted(p for p in pairs if score[p] < min(score.values())+1e-6)
        yield (name, label, 'inv_A' if label in ('all_formal_charges', 'point_shift') else 'eV',
               len(near & set(sorted(pairs, key=score.get)[:36])),
               f'{gap:.7f}', f'{sep:.7f}', ' '.join(f'{i}-{j}' for i, j in winners))
    # Examine nonadditivity with respect to the two single shifts.
    diff = [actual[p]-sum(shift(table, (i,)) for i in p) for p in sorted(near)]
    print(name, 'first-shell pair minus single shifts span eV', min(diff), max(diff))
    print(name, 'scale-free ratio observed, fixed plane/near',
          (actual[(19, 23)]-actual[(20, 24)])/(actual[close]-actual[far]))


def comparison(green, perturbed):
    raw = read('selected_runs.csv')
    vals = {}
    for row in raw:
        if row['vacancies'] == 'full':
            continue
        key = (row['weights'], int(row['repeat']), row['file_stem'].split('-')[-1])
        d = vals.setdefault(key, {})
        d[row['system']] = (tuple(map(int, row['vacancies'].split('-'))),
                            float(row['start_eV']), float(row['end_eV']))
    for weights in ('0.3.0', 'r2scan'):
        for size in (2, 3):
            out = []
            for a, b in [('near', 'far'), ('plane', 'other')]:
                u, v = (vals[weights, size, m] for m in (a, b))
                check(u['W'][0] == u['host'][0] and v['W'][0] == v['host'][0], 'sites')
                g = points(green[size], u['W'][0])-points(green[size], v['W'][0])
                h = points(perturbed[size], u['W'][0])-points(perturbed[size], v['W'][0])
                fixed, relaxed = [(u['W'][i]-v['W'][i])-(u['host'][i]-v['host'][i])
                                  for i in (1, 2)]
                if size == 2 and a == 'near':
                    k_fixed, k_relaxed = fixed/g, relaxed/g
                out.append((g, h, fixed, relaxed))
                yield (weights, size, a, b,
                       *(f'{x:.7f}' for x in (g, h, fixed, g*k_fixed, g*COULOMB/ELECTRONIC,
                                            relaxed, g*k_relaxed, g*COULOMB/STATIC)))
            print(weights, size, 'plane/near ratios, scalar, anisotropic, fixed, relaxed',
                  *(round(b/a, 5) for a, b in zip(*out)))


def emit(name, header, rows):
    stream = StringIO()
    w = writer(stream, lineterminator='\n')
    w.writerow(header.split(','))
    w.writerows(rows)
    file = ROOT/'review'/name
    if sys.argv[1:] == ['--write']:
        file.write_text(stream.getvalue())
    check(file.read_text() == stream.getvalue(), name)


if __name__ == '__main__':
    check_cif(ROOT/'1514066.cif')
    green = {n: get(n) for n in (2, 3)}
    perturb = {n: get(n, .85) for n in (2, 3)}
    bare = ionic(.30, 4, 9)
    alt = ionic(.38, 5, 11)
    check(max(abs(bare[k]-alt[k]) for k in bare) < 1e-9, 'formal control stability')
    emit('shell.csv', 'model,metric,units,two_near_in_lowest_36,one_minus_two_gap,zero_minus_one_gap,winners',
         (row for name in ['mp.csv', 'transfer.csv'] for row in summary(green[2], fixed(name), name, bare)))
    emit('controls.csv', 'model,repeat,first,second,geometry_inv_A,anisotropic_inv_A,fixed_eV,'
         'fit_fixed_eV,electronic_eV,relaxed_eV,fit_relaxed_eV,static_eV',
         comparison(green, perturb))
