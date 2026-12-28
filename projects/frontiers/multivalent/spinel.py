"""F03. Can an additive correction repair a spinel barrier comparison?"""
import argparse
import csv
from fractions import Fraction as Q
from hashlib import sha256
from io import StringIO
from itertools import product
import json
from math import exp, log
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
RAW = {
    'EM-COMPLETE-DATASET.json': 'fe8347abbbdb6d941805f645b7d5651eb919ecd3649c12f44535b948a737d8cd',
    'TABULATION-GIT-HUB.xlsx': 'a460c28feca0157d25d066c2a7b85056da43bd019332ec0226a4cc96583ea45d',
}
IONS = ('Mg', 'Ca', 'Zn')
HOSTS = ('Co', 'Cr')
LOADS = (1, 7)
KB = 0.08617333262145  # meV/K


def extract(root):
    """Join the two Devi et al. sources. Raw inputs stay external."""
    from openpyxl import load_workbook

    for file, digest in RAW.items():
        if sha256((root / file).read_bytes()).hexdigest() != digest:
            raise ValueError('Unexpected source bytes: ' + file)
    data = json.loads((root / 'EM-COMPLETE-DATASET.json').read_bytes())
    book = load_workbook(root / 'TABULATION-GIT-HUB.xlsx', read_only=True, data_only=True)
    try:
        rows = list(book['COMPLETE-TABUATION'].values)
    finally:
        book.close()
    if (len(rows) != 620 or len(data) != 619 or
            rows[0][6:9] != ('sys_name', 'MIGRATION BARRIER(eV)', 'MACE-RELAX')):
        raise ValueError('Source format changed')
    selected = {}
    for obj in data:
        if (obj['XC'], obj['space_group'], obj['crystal_class']) != ('GGA', 'Fd-3m', 'SPINEL'):
            continue
        if not obj['bibtex'].startswith('@article{canepa2017odyssey,'):
            continue
        match = re.fullmatch(r'(Mg|Ca|Zn)(1|7) ([A-Z][a-z]?)16 O32', obj['formula'])
        if not match:
            continue
        ion, n, host = match.groups()
        n = int(n)
        name = obj['sys_name']
        [(sheet_row, row)] = [(i, row) for i, row in enumerate(rows, 1) if row[6] == name]
        if row[7] != obj['target'] or row[2] != 'GGA' or row[4] != 'Fd-3m':
            raise ValueError('Composition or barrier mismatch')
        for pos in ('structure_ini', 'structure_fin'):
            elems = obj[pos]['elements']
            if (elems.count(ion), elems.count(host), elems.count('O'), len(elems)) != (n, 16, 32, n+48):
                raise ValueError('Unexpected supercell')
        key = (ion, host, n)
        values = [Q(str(x))*1000 for x in row[7:9]]
        if key in selected or any(v.denominator != 1 for v in values):
            raise ValueError('Duplicate or fractional meV')
        selected[key] = dict(ion=ion, host=host, n=n, jid=obj['jid'], sheet_row=sheet_row,
                             name=name, target_meV=int(values[0]), relaxed_meV=int(values[1]))
    return [selected[k] for k in sorted(selected)]


def complete(rows):
    keys = {(r['ion'], r['host'], int(r['n'])) for r in rows}
    return sorted(h for h in {k[1] for k in keys}
                  if all((i, h, n) in keys for i, n in product(IONS[:2], LOADS)))


def table(rows, column):
    if complete(rows) != sorted(HOSTS):
        raise ValueError('Unexpected complete host panel')
    panel = {(r['ion'], r['host'], int(r['n'])): Q(r[column])
             for r in rows if r['host'] in HOSTS}
    if set(panel) != set(product(IONS, HOSTS, LOADS)):
        raise ValueError('Incomplete grid')
    return panel


def sign(host, n):
    return (1 if host == 'Co' else -1) * (1 if n == 7 else -1)


def contrast(panel, ion):
    return sum(sign(h, n) * panel[ion, h, n] for h, n in product(HOSTS, LOADS))


def minimax(panel, ions):
    """Exact Chebyshev distance in meV from the additive two-factor space."""
    delta = {ion: contrast(panel, ion) for ion in ions}
    center = (max(delta.values()) + min(delta.values())) / 2
    fitted = {(i,h,n): panel[i,h,n] - sign(h,n)*(delta[i]-center)/4
              for i,h,n in product(ions, HOSTS, LOADS)}
    return (max(delta.values()) - min(delta.values())) / 8, fitted


def extension(rows, gain, radius):
    """All 17 labels, including Ni. Tight interval for a missing *residual*."""
    residual = {(r['ion'],r['host'],int(r['n'])):
                Q(r['target_meV'])-gain*Q(r['relaxed_meV']) for r in rows}
    nodes = IONS + HOSTS + ('Ni',)
    if set(residual) != set(product(IONS, HOSTS + ('Ni',), LOADS)) - {('Ca','Ni',7)}:
        raise ValueError('Unexpected sparse panel')
    distances = {(i,i): Q(0) for i in nodes}
    for i,h,n in residual:
        if n == 7:
            change = residual[i,h,7] - residual[i,h,1]
            distances[h,i] = change + 2*radius
            distances[i,h] = -change + 2*radius
    for k,i,j in product(nodes, repeat=3):
        if (i,k) in distances and (k,j) in distances:
            bound = distances[i,k] + distances[k,j]
            distances[i,j] = min(bound, distances.get((i,j), bound))
    if any(distances[t,t] < 0 for t in nodes):
        raise ValueError('Negative cycle, specified error cannot suffice')
    return (residual['Ca','Ni',1]-distances['Ca','Ni']-2*radius,
            residual['Ca','Ni',1]+distances['Ni','Ca']+2*radius)


def completion(rows):
    for gain in (Q(0), Q(1,2), Q(1)):
        radius = Q(791+376*gain,8)
        lo,hi = extension(rows,gain,radius)
        yield dict(gain=float(gain), max_error_meV=float(radius),
                   missing_residual_min_meV=float(lo), missing_residual_max_meV=float(hi))


def certificate(rows):
    y = table(rows, 'target_meV')
    m = table(rows, 'relaxed_meV')
    for ion in IONS:
        yield dict(ion=ion, target_Co_rich_minus_lean_meV=y[ion,'Co',7]-y[ion,'Co',1],
                   target_Cr_rich_minus_lean_meV=y[ion,'Cr',7]-y[ion,'Cr',1],
                   target_contrast_meV=contrast(y,ion), relaxed_contrast_meV=contrast(m,ion))


def sensitivity(rows):
    y = table(rows, 'target_meV')
    m = table(rows, 'relaxed_meV')
    for gain in (Q(0), Q(1,2), Q(1)):
        diff = {k: y[k]-gain*m[k] for k in y}
        for ions in (IONS[:2], IONS):
            bound, _ = minimax(diff, ions)
            for err in (0, 50, 100, 150):
                floor = max(Q(0), bound-err)
                yield dict(ions='/'.join(ions), gain=float(gain), uncertainty_meV=err,
                           best_fit_meV=float(bound), guaranteed_floor_meV=float(floor),
                           equal_prefactor_factor_298K=f'{exp(float(floor)/(KB*298.15)):.6f}')


def rankings(rows):
    y = table(rows, 'target_meV')
    m = table(rows, 'relaxed_meV')
    for host, n in product(HOSTS, LOADS):
        diff = int(y['Ca',host,n] - y['Mg',host,n])
        mdiff = int(m['Ca',host,n] - m['Mg',host,n])
        for temp, ratio, error in product((273.15,298.15,333.15),(1,10,100),(0,50,100)):
            margin = abs(diff)-2*error-KB*temp*log(ratio)
            yield dict(host=host, n=n, target_Ca_minus_Mg_meV=diff, relaxed_Ca_minus_Mg_meV=mdiff,
                       temperature_K=temp, prefactor_ratio_cap=ratio, per_label_error_meV=error,
                       margin_meV=f'{margin:.6f}',
                       guaranteed_faster=('Mg' if diff > 0 else 'Ca') if margin > 0 else 'unknown')


def csv_text(rows):
    rows = list(rows)
    stream = StringIO()
    writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue()


def verify(source=None, write=False):
    with (HERE / 'inputs.csv').open() as stream:
        rows = list(csv.DictReader(stream))
    if source:
        raw = extract(source)
        if csv_text(raw) != (HERE / 'inputs.csv').read_text():
            raise ValueError('Input table differs from primary sources')
        print('Verified migration data extraction and the xlsx join')
    for key, fn in [('contrasts',certificate), ('sensitivity',sensitivity), ('rankings',rankings),
                    ('completion',completion)]:
        text = csv_text(fn(rows))
        path = HERE / (key + '.csv')
        if write:
            path.write_text(text)
        elif text != path.read_text():
            raise ValueError('Stale output: ' + key)
        print(key, len(text.splitlines()) - 1, 'rows')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, help='directory containing the two original files')
    parser.add_argument('--write', action='store_true', help='regenerate calculated tables')
    args = parser.parse_args()
    verify(args.source, args.write)
