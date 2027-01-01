"""Independent raw-source audit with Python 3.11+ and no network or project imports.

    python3 -B independent.py fi.zip ra.csv

Pass the original data.zip (Zenodo 18429013) and Conductivtiy_experiment.csv
(Zenodo 7244939) under any filenames. Check file hashes before parsing. A trace
means a contiguous temperature block in the Li CSV or a single experimentID
in the second CSV. Neither definition certifies an independent sample.
"""

import argparse
import csv
import hashlib
import io
import math
import statistics
import zipfile
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import pairwise
from pathlib import Path

FI_HASH = '913859490f6d4fc3c0c74b57bd96445fa25a3b55ba575f5936998fab1ba77612'
RA_HASH = '22b3445590b2d3a5c3ce48c9f784ca8af795dc66181eb0efc347efe31849c994'
GRID = tuple(range(-30, 61, 10))
EXTENDED = tuple(sorted((*GRID, 25, 26, 27, 70)))
SPECIES = ('EC', 'PC', 'EMC', 'LiFSI', 'LiPF6')
MW = (88.062, 102.089, 104.105, 187.06, 151.904)  # g/mol


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def authenticate(path, expected):
    with path.open('rb') as f:
        check(hashlib.file_digest(f, 'sha256').hexdigest() == expected, f'Wrong source {path}')


@dataclass
class Trace:
    line: int  # First physical line in the CSV, header is line 1
    grams: tuple
    k: dict  # mS/cm by integer °C
    printed: tuple = ()  # Original mmol in the Li file

    @property
    def mmol(self):
        return tuple(1000 * g / mass for g, mass in zip(self.grams, MW))

    @property
    def solvent(self):
        return sum(self.grams[:3])

    def middle(self, use_reported=False):
        salt = sum((self.printed if use_reported else self.mmol)[3:])
        return 0.8 <= salt / self.solvent <= 1.2

    def low(self):
        return self.k[-20] < 1.25

    def flag(self):
        return self.k[0] / self.k[20] < 0.52

    def increasing(self):
        return all(lo < hi for lo, hi in pairwise(self.k.values()))


def lithium(path):
    traces = []
    mismatch = []
    with zipfile.ZipFile(path) as z, z.open('data/Li/raw/hts_data.csv') as src:
        rows = csv.DictReader(io.TextIOWrapper(src, encoding='utf-8', newline=''))
        for line, row in enumerate(rows, 2):
            temp = 1000 / float(row['inverse temperature']) - 273.15
            t = round(temp)
            check(abs(t - temp) < 1e-9, f'Off-grid temperature on line {line}')
            g = tuple(float(row[name + '_g']) for name in SPECIES)
            n = tuple(float(row[name + '_mmol']) for name in SPECIES)
            if t == -30:
                traces.append(Trace(line, g, {}, n))
            tr = traces[-1]
            check((tr.grams, tr.printed) == (g, n) and t not in tr.k, f'Trace break on line {line}')
            tr.k[t] = 1000 * float(row['conductivity'])
            for name, actual, printed in zip(SPECIES, tr.mmol, n):
                if abs(actual - printed) > 1e-9:
                    mismatch.append((line, name))
    check(Counter(tuple(tr.k) for tr in traces) == {GRID: 1063, EXTENDED: 22}, 'Li grids')
    check(mismatch == [(i, 'LiFSI') for i in range(4532, 4552)], 'Gram-to-mmol discrepancies')
    check(len({tr.grams for tr in traces if 4532 <= tr.line <= 4551}) == 1, 'Recipe identity')
    check(len({tr.grams for tr in traces}) == 210, 'Li mass vectors')
    check(len({(tr.grams, tr.printed) for tr in traces}) == 211, 'Li mass-plus-mmol vectors')
    print('Li: 1085 blocks, 210 mass recipes, 211 mass-plus-mmol recipes.')
    print('LiFSI mass and mmol disagree on lines 4532–4551 of one mass recipe.')
    return traces


def check_metadata(metadata, tr):
    """Read only delimited numeric fields in the source's dictionary-like text."""
    for index, name in ((0, 'EC'), (1, 'PC'), (2, 'EMC'), (4, 'LiPF_6')):
        section = metadata.split("'" + name + "': {", 1)[1].split('}', 1)[0]
        if not section:
            check(tr.grams[index] == 0, f'Missing amounts on line {tr.line}')
            continue
        mass = float(section.split("'molarMass': ", 1)[1].split(',', 1)[0])
        amount = float(section.split("'substanceAmount': ", 1)[1].split(',', 1)[0])
        check(abs(mass * amount / 1000 - tr.grams[index]) < 1e-10, f'Mass on line {tr.line}')
        if index == 4:  # Archive uses both 151.904 and 151.90418 g/mol.
            check((0.8 <= amount / tr.solvent <= 1.2) == tr.middle(), 'RA molality bin')


def rahmanian(path):
    by_id = {}
    with path.open(encoding='utf-8', newline='') as f:
        rows = csv.DictReader(f, delimiter=';')
        next(rows)  # symbol row
        units = next(rows)
        check(units['EIS_conductivity'] == 'S/cm' and units['temperature'] == '°C', 'Units')
        for line, row in enumerate(rows, 4):
            g = tuple(float(row[x]) for x in ('EC', 'PC', 'EMC')) + (0., float(row['LiPF_6']))
            tr = by_id.setdefault(row['experimentID'], Trace(line, g, {}))
            check_metadata(row['metadata'], tr)
            temp = float(row['temperature'])
            check(g == tr.grams and temp.is_integer() and temp not in tr.k, f'Bad ID on line {line}')
            k = float(row['EIS_conductivity'])
            constant = float(row['cell_constant,_standard_deviation'].split(',')[0].lstrip('('))
            check(math.isclose(k, constant / float(row['EIS_resistance']), rel_tol=1e-11),
                  f'Conductivity and resistance disagree on line {line}')
            tr.k[int(temp)] = 1000 * k
    runs = list(by_id.values())
    check(Counter(tuple(tr.k) for tr in runs) == {GRID: 499, GRID[1:]: 5}, 'Rahmanian grids')
    check(len({tr.grams for tr in runs}) == 109, 'Rahmanian mass vectors')
    print('Rahmanian: 504 experiment IDs, 109 mass recipes, 5035 cell constant / R checks.')
    return runs


def pairs(runs, tolerance):
    """Match by solvent mass percentages and LiFSI mole percentage of salt."""
    groups = defaultdict(list)
    for tr in runs:
        composition = tuple(100 * x / tr.solvent for x in tr.grams[:3])
        fsi = 100 * tr.mmol[3] / sum(tr.mmol[3:])
        for pc in (0, 7):
            if max(abs(x - y) for x, y in zip(composition, (70 - pc, pc, 30))) > tolerance:
                continue
            for f in (0, 10, 50, 90, 100):
                if abs(fsi - f) <= tolerance:
                    groups[pc, f].append(tr)
    return groups


def report_gaps(middle, groups):
    """Assess large splits without choosing an absolute conductivity cutoff.

    Trimming the smallest and largest value requires two original observations
    on each side of the gap. This changes eligibility from n>=2 to n>=4.
    """
    by_mass = defaultdict(list)
    for tr in middle:
        by_mass[tr.grams].append(tr)
    controls = {group[0].grams for (pc, _), group in groups.items() if pc == 0}
    single = groups[7, 10][0].grams

    def gap(rows, t, trim, normalize):
        v = sorted(tr.k[t] / (tr.k[40] if normalize else 1) for tr in rows)
        if trim:
            v = v[1:-1]
        return max(b / a for a, b in pairwise(v))

    print('Focus = five controls. For untrimmed subzero comparisons also include '
          'the PC recipe with 10 mol% LiFSI.')
    for t, norm in [(-30, False), (-20, False), (-10, False), (0, False), (-20, True)]:
        for trim in (False, True):
            scores = {g: gap(rows, t, trim, norm) for g, rows in by_mass.items()
                      if len(rows) >= (4 if trim else 2)}
            order = sorted(scores, key=scores.get, reverse=True)
            check(len(scores) == (74 if trim else 78), 'Eligible recipes for gap ranking')
            ranks = sorted(order.index(g) + 1 for g in controls)
            if t == 0:
                check(ranks == [1, 2, 3, 4, 6 if trim else 5], 'Zero-degree ranks')
            elif trim:
                check(set(order[:5]) == controls, 'Trimmed cold ranks')
            else:
                check(set(order[:6]) == controls | {single}, 'Untrimmed cold ranks')
            focus = controls | ({single} if t < 0 and not trim else set())
            lo, hi = min(scores[g] for g in focus), max(scores[g] for g in focus)
            other = max(scores[g] for g in scores if g not in focus)
            print(f'{t:3} °C, divide by κ(40)={norm}, trim={trim}, n={len(scores)}: '
                  f'control ranks {ranks}, PC 10 mol% LiFSI rank {order.index(single)+1}, '
                  f'focus range {lo:.4f}–{hi:.4f}, other max {other:.4f}')


def report_pairs(middle):
    groups = pairs(middle, 0.25)
    check(groups == pairs(middle, 1) == pairs(middle, 5), 'Composition tolerances')
    check(len(groups) == 10, 'Recipe count')
    expected = {0: [(5, 8), (6, 8), (3, 6), (4, 6), (3, 8)],
                7: [(0, 4), (1, 6), (0, 6), (0, 4), (0, 6)]}
    for pc in (0, 7):
        sets = [groups[pc, f] for f in (0, 10, 50, 90, 100)]
        check(all(len({tr.grams for tr in group}) == 1 for group in sets), 'Multiple recipes')
        observed = [(sum(tr.low() for tr in group), len(group)) for group in sets]
        check(observed == expected[pc], f'Low counts at PC {pc}%')
        starts = sorted(tr.line for group in sets for tr in group)
        if pc == 0:
            check(starts == list(range(2702, 3062, 10)), 'Control order')
        else:
            check(starts == [*range(3062, 3222, 10), *range(3882, 3982, 10)], 'PC order')
        print(f'PC {pc}% low/total at 0, 10, 50, 90, 100 mol% LiFSI:',
              ' '.join(f'{n}/{total}' for n, total in observed))
        for t in (20, 60):
            values = [[tr.k[t] for tr in group] for group in sets]
            cv = [100 * statistics.stdev(v) / statistics.mean(v) for v in values]
            print(f'  +{t} °C within-recipe sample CV range {min(cv):.2f}% to {max(cv):.2f}%')
    report_gaps(middle, groups)
    bad = [tr for tr in middle if not tr.increasing()]
    check([tr.line for tr in bad] == [2832] and bad[0].low(), 'Nonmonotonic control')
    print('Removing the sole nonmonotonic Li trace in range gives 20/35 vs 1/26.')


def check_screen(name, runs, expected):
    cells = Counter((tr.low(), tr.flag()) for tr in runs)
    matrix = tuple(cells[low, flag] for low in (True, False) for flag in (True, False))
    check(matrix == expected, f'Screen disagreement for {name}')
    print(f'{name}: n={len(runs)}, recipes={len({tr.grams for tr in runs})}, TP FN FP TN={matrix}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('fi', type=Path)
    parser.add_argument('ra', type=Path)
    args = parser.parse_args()
    authenticate(args.fi, FI_HASH)
    authenticate(args.ra, RA_HASH)
    li, ra = lithium(args.fi), rahmanian(args.ra)
    check({tr.grams for tr in li}.isdisjoint(tr.grams for tr in ra), 'Overlapping mass vectors')
    middle = [tr for tr in li if tr.middle()]
    second = [tr for tr in ra if tr.middle()]
    check(len({tr.grams for tr in middle}) == 78 and len({tr.grams for tr in second}) == 21,
          'In-range mass counts')
    report_pairs(middle)
    check_screen('Li, gravimetric', middle, (22, 0, 0, 475))
    check_screen('Li, reported mmol', [tr for tr in li if tr.middle(True)], (22, 0, 0, 473))
    check_screen('Rahmanian', second, (0, 0, 12, 48))
    check_screen('Rahmanian, increasing only', [tr for tr in second if tr.increasing()], (0, 0, 3, 38))
    check(len({tr.grams for tr in second if tr.flag()}) == 11, 'False-positive recipes')
    max_ec = max(100 * tr.grams[0] / tr.solvent for tr in second)
    check(max_ec < 41, 'Secondary recipe coverage')
    print(f'Rahmanian in range: 11 recipes with flags, maximum EC {max_ec:.2f}% of solvent.')
    # A constant scale factor cancels in k(-20)/k(40). This reuses the -20
    # endpoint, so the contrast is a sensitivity check, not new validation.
    low_max = max(tr.k[-20] / tr.k[40] for tr in middle if tr.low())
    high_min = min(tr.k[-20] / tr.k[40] for tr in middle if not tr.low())
    check(low_max < high_min, 'Normalized endpoint overlap')
    print(f'Li κ(−20)/κ(40) low maximum {low_max:.6f}, other minimum {high_min:.6f}.')


if __name__ == '__main__':
    main()
