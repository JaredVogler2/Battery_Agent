"""Check paired CHGNet tables, force logs, structures and thermodynamic cycles.

No ML dependencies for replay of the archived arithmetic. Energies are total
energies in eV. Empty, single and double removals are keyed by original Li IDs.
"""
from argparse import ArgumentParser
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from hashlib import sha256
from io import StringIO
from itertools import combinations
from math import dist, hypot, isfinite
from pathlib import Path

from crystal import check_cif, expand, lattice, vector, distance
from network import HERE, FILES, WEIGHTS, all_sites, LI
from orbit import classes, group, orbit, representative, shell
from relax import CANDIDATES, GROUPS, lift, stem

ATOMS = expand()
NEAR = shell()
ALL = tuple(all_sites())
SINGLES = tuple(p for p in ALL if len(p) == 1)
PAIRS = tuple(p for p in ALL if len(p) == 2)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def pair_id(p):
    return '-'.join(map(str, p)) or 'full'


def nclose(p):
    return len(NEAR.intersection(p))


def elements(p):
    return '+'.join(sorted(ATOMS[k-1].site for k in p)) or 'full'


def geometry(size, vac, doped):
    axes = lattice(size)
    return {a.index: ('W' if doped and a.index == 1 else a.element, vector(a.frac, axes))
            for a in expand(size) if a.index not in vac}


def geometry_check():
    check_cif(HERE/'1514066.cif')
    require(len(ALL) == len(set(ALL)) == 529 and len(PAIRS) == 496, 'coverage')
    require(Counter(map(nclose, PAIRS)) == {0: 253, 1: 207, 2: 36}, 'shell counts')
    # Compute periodic distance matrix once. Every group operation preserves
    # species, crystallographic site and distances, not the magnetic order.
    d = [[0.]*97 for _ in range(97)]
    for a, b in combinations(ATOMS, 2):
        d[a.index][b.index] = d[b.index][a.index] = distance(a, b)
    require(min(d[1][i] for i in LI if i not in NEAR) > 4, 'outer radius')
    for doped in (False, True):
        for op in group(w=doped):
            require(not doped or op[1] == 1, 'changed dopant')
            for i in range(1, 97):
                require(ATOMS[i-1].site == ATOMS[op[i]-1].site, 'site')
                for j in range(1, i):
                    require(abs(d[i][j]-d[op[i]][op[j]]) < 1e-7, (doped, i, j, 'distance'))
        require(Counter(p for r in classes(doped) for p in orbit(r, doped)) ==
                Counter(ALL), 'incorrect orbit multiplicity')


def read_fixed(key):
    with (HERE/FILES[key]).open() as stream:
        baseline = {}
        for r in csv.DictReader(stream):
            p = tuple(i for i in (int(r['Li_1']), int(r['Li_2'])) if i)
            require(p not in baseline, ('duplicate', p))
            baseline[p] = (float(r['host_eV']), float(r['W_eV']))
            require(all(map(isfinite, baseline[p])), ('finite', p))
    require(tuple(baseline) == ALL, 'order or missing rows')
    return baseline


def symmetry_errors(baseline, doped):
    result = {}
    for r in classes(doped):
        vals = [baseline[p][doped] for p in orbit(r, doped)]
        result[r] = max(vals)-min(vals)
    return result


@dataclass(frozen=True)
class Run:
    name: str
    vac: tuple
    size: int
    doped: bool
    steps: int
    initial: float
    final: float
    fmax: float
    drmax: float
    li_max: float
    max_rise: float
    csv_hash: str
    xyz_hash: str


def read_run(root, name, vac, size, doped, tol=.03):
    log = root/(name+'.csv')
    xyz = root/(name+'.xyz')
    with log.open() as stream:
        records = list(csv.DictReader(stream))
    require(1 <= len(records) <= 500, (name, 'steps'))
    vals = []
    for step, r in enumerate(records):
        require(int(r['step']) == step, (name, 'step order'))
        e, force, dx = (float(r[k]) for k in ('eV', 'fmax_eV_A', 'drmax_A'))
        require(all(map(isfinite, (e, force, dx))) and min(force, dx) >= 0, name)
        vals.append(e)
    require(float(records[0]['drmax_A']) == 0, (name, 'initial displacement'))
    require(force <= tol and e <= vals[0]+.0002, (name, 'convergence'))
    coords = geometry(size, vac, doped)
    lines = xyz.read_text().splitlines()
    require(len(coords) == int(lines[0]) == len(lines)-2, (name, 'count'))
    require(lines[1].split()[0] == name, (name, 'name'))
    fmax = drmax = li_max = 0.
    total = [0., 0., 0.]
    for i, line in zip(coords, lines[2:], strict=True):
        data = line.split()
        el, start = coords[i]
        require(len(data) == 8 and int(data[4]) == i and data[0] == el, (name, i))
        x = tuple(map(float, data[1:4]))
        f = tuple(map(float, data[5:]))
        require(all(map(isfinite, x+f)), (name, i, 'finite'))
        dr = dist(start, x)
        drmax = max(drmax, dr)
        if el == 'Li':
            li_max = max(li_max, dr)
        fmax = max(fmax, hypot(*f))
        for j in range(3):
            total[j] += f[j]
    require(hypot(*total) < .001, (name, 'net force', total))
    require(abs(fmax-force) < 1e-7 and abs(drmax-dx) < 1e-7, (name, 'geometry'))
    return Run(name, vac, size, doped, len(records)-1, vals[0], e, fmax, drmax,
               li_max, max([0.] + [b-a for a, b in zip(vals, vals[1:])]),
               sha256(log.read_bytes()).hexdigest(), sha256(xyz.read_bytes()).hexdigest())


def selected(key, folder):
    controls = {}
    for size in (2, 3):
        for label in (CANDIDATES if size == 2 else GROUPS['primary']):
            controls[size, label] = tuple(
                read_run(folder, stem(key, label, doped, size),
                         lift(label, size), size, doped) for doped in (False, True))
    return controls


def shift(vals, identity, baseline=()):
    return (vals[identity][1]-vals[baseline][1])-(vals[identity][0]-vals[baseline][0])


def interaction(vals, p, doped):
    i, j = p
    return vals[p][doped]+vals[()][doped]-vals[i,][doped]-vals[j,][doped]


def controls(key, runs):
    for size in (2, 3):
        for stage in ('initial', 'final'):
            vals = {k: tuple(getattr(r, stage) for r in v) for (s, k), v in runs.items() if s == size}
            # Include raw within-cell and matched parent differences separately.
            for p, q in [('near', 'far'), ('plane', 'other')]:
                dh, dw = (vals[p][w]-vals[q][w] for w in (False, True))
                ds = shift(vals, p, q)
                require(abs(ds-dw+dh) < 1e-9, 'thermodynamic identity')
                yield (key, size, stage, p, q, pair_id(lift(p, size)), pair_id(lift(q, size)),
                       dw, dh, ds, shift(vals, p, 'full'), shift(vals, q, 'full'))


def run_rows(key, runs):
    for r in runs:
        yield (key, r.name, 'W' if r.doped else 'host', r.size, pair_id(r.vac), r.steps,
               r.initial, r.final, r.final-r.initial, r.fmax, r.drmax, r.li_max,
               r.max_rise, r.csv_hash, r.xyz_hash)


def pair_table(key, vals, stage='fixed'):
    for p in ALL:
        if len(p) < 2:
            continue
        si, sj = (shift(vals, (i,)) for i in p)
        sp = shift(vals, p)
        h, w = (interaction(vals, p, doped) for doped in (False, True))
        require(abs(sp-si-sj-w+h) < 1e-8, (key, p))
        yield (key, stage, *p, elements(p), nclose(p), pair_id(representative(p, False)),
               pair_id(representative(p, True)), vals[p][0], vals[p][1], sp, si+sj,
               h, w, w-h)


def numeric(x):
    if isinstance(x, float):
        require(isfinite(x), 'finite')
        return format(x, '.9f')
    return x


def emit(file, rows, write):
    s = StringIO()
    writer = csv.writer(s, lineterminator='\n')
    writer.writerows([[numeric(x) for x in row] for row in rows])
    data = s.getvalue()
    if write:
        file.write_text(data)
    require(file.read_text() == data, ('stale', file.name))


def describe(key, vals, stage='fixed'):
    # Pairs differ in host cost. Report both W-only and substitution contrasts.
    for metric, fn in [
        ('W', lambda p: vals[p][1]-vals[()][1]),
        ('host', lambda p: vals[p][0]-vals[()][0]),
        ('substitution', lambda p: shift(vals, p)),
        ('W_interaction', lambda p: interaction(vals, p, True)),
        ('host_interaction', lambda p: interaction(vals, p, False)),
        ('interaction_change', lambda p: interaction(vals, p, True)-interaction(vals, p, False))
    ]:
        ranked = sorted(PAIRS, key=fn)
        for n in range(3):
            pairs = [p for p in ranked if nclose(p) == n]
            best, worst = pairs[0], pairs[-1]
            yield (key, stage, metric, n, len(pairs), pair_id(best), fn(best), pair_id(worst),
                   fn(worst), sum(map(fn, pairs))/len(pairs), sum(fn(p) < 0 for p in pairs),
                   sum(nclose(p) == n for p in ranked[:36]))


def check_runs(runs, vals):
    errors = {}
    for (size, _), pair in runs.items():
        if size == 2:
            for r in pair:
                diff = abs(vals[r.vac][r.doped]-r.initial)
                require(diff < .0002, (r.name, 'initial energy', diff))
                errors[r.name] = diff
    return max(errors.values())


RUN_HEADER = ('weights', 'file_stem', 'system', 'repeat', 'vacancies', 'steps', 'start_eV',
              'end_eV', 'relaxation_eV', 'force_max_eV_A', 'max_shift_A', 'max_Li_shift_A',
              'largest_rise_eV', 'csv_sha256', 'xyz_sha256')
CONTROL_HEADER = ('weights', 'repeat', 'stage', 'A', 'B', 'sites_A', 'sites_B', 'W_A_minus_B_eV',
                  'host_A_minus_B_eV', 'closed_A_minus_B_eV', 'closed_A_eV', 'closed_B_eV')
PAIR_HEADER = ('weights', 'stage', 'i', 'j', 'sites', 'n_close', 'host_rep', 'W_rep',
               'host_eV', 'W_eV', 'closed_pair_eV', 'closed_single_sum_eV',
               'host_interaction_eV', 'W_interaction_eV', 'interaction_change_eV')
CLASS_HEADER = ('weights', 'stage', 'metric', 'n_close', 'n_pairs', 'min_sites',
                'min_eV', 'max_sites', 'max_eV', 'mean_eV', 'negative', 'among_lowest_36')


def primary(folder=HERE, write=False):
    geometry_check()
    tables = [RUN_HEADER], [CONTROL_HEADER], [PAIR_HEADER], [CLASS_HEADER]
    logs, primary_rows, pairs, classes_out = tables
    err_rows = [('weights', 'largest_host_orbit_spread_eV', 'largest_W_orbit_spread_eV',
                 'largest_vs_first_step_eV')]
    names = set()
    for key in WEIGHTS:
        vals = read_fixed(key)
        runs = selected(key, folder/'opt')
        start_error = check_runs(runs, vals)
        spreads = tuple(max(symmetry_errors(vals, w).values()) for w in (False, True))
        require(max(spreads) < .0002, 'fixed symmetry')
        err_rows.append((key, *spreads, start_error))
        items = [r for v in runs.values() for r in v]
        logs.extend(run_rows(key, items))
        names.update(r.name for r in items)
        primary_rows.extend(controls(key, runs))
        pairs.extend(pair_table(key, vals))
        classes_out.extend(describe(key, vals))
    for suffix in ('xyz', 'csv'):
        require({p.stem for p in (folder/'opt').glob('*.'+suffix)} == names, 'control inventory')
    for name, rows in zip(('selected_runs', 'primary_contrasts', 'fixed_pairs', 'fixed_ranges',
                           'numeric_controls'), (*tables, err_rows), strict=True):
        emit(folder/(name+'.csv'), rows, write)
    print('Checked', len(names), 'optimizations and', len(pairs)-1, 'fixed vacancy pairs.')
    return tables


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--folder', type=Path, default=HERE)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    primary(args.folder, args.write)
