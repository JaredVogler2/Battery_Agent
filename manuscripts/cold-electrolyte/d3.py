"""Replay Fischer et al. D3 filtering from the complete Li measurements.

Requires NumPy. Use --archive with the v0.1.2 ZIP from Zenodo 20748573.
The source notebooks are read as JSON and never run. The initial cluster
screen is taken as a no-op from its saved output. The subsequent draws,
peer decisions, two 50-fit series and disagreement decisions are recomputed.

The CSV covers all ten matched recipes, the four Figure S5 panels and all
recipes with a disagreement deletion. Counts include all temperatures but
the retrospective low flag applies only at −20 °C. A fit evaluated below its
lowest input temperature is an extrapolation. Trace names identify the F21
table rows and do not certify that a given vial was followed.
"""
import argparse
import base64
from collections import defaultdict
import csv
from dataclasses import dataclass
import hashlib
import io
import json
from math import log10
from pathlib import Path
import re
from zipfile import ZipFile

import numpy as np

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[1] / 'projects/frontiers/cold-electrolyte/data/curves.csv'
CURVES_SHA = 'de09167b8fafdb93bf34ecbf902128b2173ec576e0e4ee8218f164c047edb1ed'
ARCHIVE_SHA = '5c0fbca63edfcf4b50aba498daf0029297d429179d60b4437288236e62516166'
FIGURE_SHA = '757c984acdec2ea213390bd51edaa6d14c7422ce5b84b7562535c9456aa5d91c'
ORIGINAL = ('Y055', 'Y054', 'Y053', 'Y052', 'Y051')
SUBSTITUTED = ('Y061', 'Y060', 'Y058', 'Y057', 'Y056')
# Manual transcriptions of notebook 1.3, cell 10. Printed formulation
# features, normalized Filtered coefficients and their sample SDs, in order.
PANELS = {
    57: ('a', 'Y131', (.017, .108, .542, 0), (-.421, .429, .217), (.013, .106, .132)),
    62: ('b', 'Y052', (.077, .102, .734, 0), (-.696, .302, 1.088), (.014, .144, .175)),
    163: ('c', 'Y055', (.074, 1, .735, 0), (-.667, .375, 1.080), (.005, .074, .077)),
    180: ('d', 'Y044', (.094, 1, 0, .304), (-.890, .453, .233), (.011, .056, .054)),
}


def require(test, message):
    if not test:
        raise ValueError(message)


def pinned(path, expected):
    blob = Path(path).read_bytes()
    require(hashlib.sha256(blob).hexdigest() == expected, f'Wrong SHA-256 for {path}')
    return blob


def read_notebooks(archive):
    with ZipFile(io.BytesIO(pinned(archive, ARCHIVE_SHA))) as z:
        def cells(name):
            matches = [p for p in z.namelist() if p.endswith('/notebooks/' + name)]
            require(len(matches) == 1, name)
            return json.loads(z.read(matches[0]))['cells']

        d3 = cells('1.2_Data_preprocessing_reduced_filter.ipynb')
        s5 = cells('1.3_compare_preprocessing_schemes_Li.ipynb')
    image = base64.b64decode(s5[10]['outputs'][0]['data']['image/png'])
    require(hashlib.sha256(image).hexdigest() == FIGURE_SHA, 'S5 image changed')
    require('ids = [57, 62, 163, 180]' in ''.join(s5[10]['source'])
            and 'drop(index=194)' in ''.join(s5[3]['source']), 'S5 plot instructions changed')
    return d3


def output(cells, i):
    return '\n'.join(''.join(o.get('text', o.get('data', {}).get('text/plain', [])))
                     for o in cells[i]['outputs'])


def printed_rows(cells, i):
    """Join numeric columns across the wrapped pandas table saved in a cell."""
    data = defaultdict(list)
    for line in output(cells, i).splitlines():
        parts = line.split()
        if len(parts) > 1 and parts[0].isdigit() and re.fullmatch(r'-?\d+\.\d+', parts[1]):
            data[int(parts[0])].extend(map(float, parts[1:]))
    return data


def group(rows, key):
    result = defaultdict(list)
    for row in rows:
        result[key(row)].append(row)
    return result


@dataclass(frozen=True)
class Formula:
    identifier: int
    recipe: str
    features: tuple


@dataclass(frozen=True)
class Reading:
    formula: Formula
    temperature: int
    trace: str
    k: float  # mS/cm

    @property
    def log(self):
        return log10(self.k / 1000)  # log10(S/cm)


def data(source):
    amounts = ('LiPF6_mmol', 'LiFSI_mmol', 'EC_mmol', 'EMC_mmol', 'PC_mmol')
    raw = csv.DictReader(io.StringIO(pinned(source, CURVES_SHA).decode('utf-8')))
    # Cell 6 sorts by reported mmol (including the Y016 metadata conflict)
    # then inverse temperature. Row order in each such group is preserved.
    records = group((r for r in raw if r['trace'].startswith('Y')),
                    lambda r: tuple(float(r[k]) for k in amounts))
    rows = []
    for i, (key, block) in enumerate(sorted(records.items()), 1):
        p, f, e, m, c = key
        x = ((p+f)/(p+f+e+m+c), p/(p+f), e/(e+m), c/(e+m+c))
        formula = Formula(i, block[0]['recipe'], x)
        require(all(r['recipe'] == formula.recipe for r in block), 'Inconsistent masses')
        for row in block:
            for name, value in row.items():
                if name.startswith('k') and value:
                    rows.append(Reading(formula, int(name[1:]), row['trace'], float(value)))
    formulas = {r.formula for r in rows}
    # Cell 17 omits the salt ratio when matching the preliminary curve.
    require(len(formulas) == len({(q.features[0], *q.features[2:]) for q in formulas}) == 211,
            'Ambiguous preliminary curve lookup')
    return sorted(rows, key=lambda r: (r.formula.identifier, -r.temperature))


def sample(raw):
    """Reinitialize the legacy sampler in every reported composition/T group."""
    draws = []
    for block in group(raw, lambda r: (r.formula, r.temperature)).values():
        selected = np.random.RandomState(42).choice(len(block), min(3, len(block)), replace=False)
        draws.extend(block[i] for i in selected)
    return draws


def peer_filter(reduced):
    """Keep singletons and points with another value within 0.10 log10 units."""
    kept = []
    for block in group(reduced, lambda r: (r.formula, r.temperature)).values():
        for a in block:
            if len(block) == 1 or any(a != b and abs(a.log-b.log) <= .10 for b in block):
                kept.append(a)
    return kept


def beta(temperature):
    return 1000 / (273.15 + temperature)


@dataclass
class Fit:
    pivot: int
    coefs: np.ndarray
    std: np.ndarray
    r2: float
    relative_mae: float
    relative_mse: float
    log_mae: float

    def predict(self, t):
        d = beta(t) - beta(self.pivot)
        a, b, c = self.coefs
        return a - b*d - c*d*d


def fits(rows, pivot):
    """Reconstruct LECA direct_sample_arrhenius at the printed pivot.

    Each call resets the generator, then draws one value per temperature,
    fit by fit, in feature order. Changing a quadratic's pivot preserves
    predictions. Check the automatic choice of 55 °C separately below.
    """
    rng = np.random.default_rng(42)
    models = {}
    blocks = group(rows, lambda r: r.formula)
    for formula in sorted(blocks, key=lambda f: f.features):
        cells = group(blocks[formula], lambda r: r.temperature)
        require(len(cells) >= 4, f'Not enough temperatures for {formula}')
        d = beta(np.array(list(cells))) - beta(pivot)
        x = np.column_stack((np.ones_like(d), -d, -d*d))
        logs = [[r.log for r in block] for block in cells.values()]
        y = np.array([[v[rng.choice(len(v), size=1, replace=False)[0]]
                       for v in logs] for _ in range(50)]).T
        coefs = np.linalg.lstsq(x, y, rcond=None)[0]
        residual = x @ coefs - y
        r2 = 1 - (residual**2).sum(axis=0) / ((y-y.mean(axis=0))**2).sum(axis=0)
        models[formula] = Fit(pivot, coefs.mean(axis=1), coefs.std(axis=1, ddof=1),
                              r2.mean(), np.abs(residual/y).mean(), ((residual/y)**2).mean(),
                              np.log(np.abs(residual).mean()))
    return models


def verify_models(cells, index, models):
    """Compare every printed upper-decile row through log(MAE), including IDs."""
    require(len(models) == 211, 'Incomplete fits')
    shown = printed_rows(cells, index)
    cutoff = np.quantile([fit.relative_mae for fit in models.values()], .9)
    selected = [j for j, fit in enumerate(models.values()) if fit.relative_mae > cutoff]
    require(list(shown) == selected and len(shown) == 21, 'Upper decile changed')
    for j, (formula, fit) in enumerate(models.items()):
        if j in shown:
            head = list(formula.features)
            if index == 19:
                head.append(formula.identifier)
            expected = [*head, *fit.coefs, *fit.std, fit.r2, fit.relative_mae,
                        fit.relative_mse, fit.log_mae]
            np.testing.assert_allclose(expected, shown[j][:-1], rtol=0, atol=5.01e-7)
    if index == 15:
        a, b, c = np.array([fit.coefs for fit in models.values()]).T

        def correlation(t):
            d = beta(t) - beta(55)
            return abs(np.corrcoef(a-b*d-c*d*d, b+2*c*d)[0, 1])

        require(min(range(-50, 101, 5), key=correlation) == 55
                and 'beta_0 temperature: 55.0' in output(cells, 15), 'Interim pivot changed')
    else:
        v = np.array([fit.std for fit in models.values()])
        np.testing.assert_allclose(1000*(v*v).mean(axis=0),
                                   list(map(float, output(cells, 25).split())),
                                   rtol=0, atol=1e-10)
        require(max(fit.log_mae for fit in models.values()) <= -2.5
                and '0 measurements removed' in output(cells, 20)
                and '[211 rows x 16 columns]' in output(cells, 21), 'Final fit count')


def verify_panels(models):
    # Notebook 1.3 drops final fit row 194 (zero-based) before comparing
    # schemes. None of the focal recipes or the panels rely on that row.
    order = list(models)
    require(order[194].recipe == 'Y206', 'S5 omitted row changed')
    for identifier, (_, recipe, printed, coef, std) in PANELS.items():
        matches = [f for f in order if tuple(round(x, 3) for x in f.features) == printed]
        require(len(matches) == 1, 'Ambiguous rounded S5 features')
        f = matches[0]
        summed = [g for g in order if np.isclose(sum(g.features), sum(f.features))]
        require(f.identifier == identifier and f.recipe == recipe and summed == [f],
                f'S5 panel mismatch for {identifier}')
        normalized = models[f].coefs - [log10(f.features[0]), 0, 0]
        np.testing.assert_allclose([normalized, models[f].std], [coef, std], rtol=0, atol=.0005)


def replay(archive, source=SOURCE):
    cells = read_notebooks(archive)
    raw = data(source)
    draws = sample(raw)
    positive = [r for r in draws if r.k > 0]
    reduced = [r for r in positive if r.temperature != -30]
    peer = peer_filter(reduced)
    # Cell 15 uses trafo_df *before* the peer exclusion. Cell 17 applies
    # residuals from this preliminary model to the peer survivors only.
    interim = fits(reduced, 55)
    final = [r for r in peer if abs(r.log-interim[r.formula].predict(r.temperature)) < .15]
    models = fits(final, 60)
    expected = [(3, f'Data points: {len(raw)}'), (6, f'[{len(draws)} rows x 7 columns]'),
                (7, 'Number of datapoints filtered out: 0,'),
                (7, f'{len(draws)-len(positive)} measurements removed'),
                (10, f'{len(positive)-len(reduced)} measurements removed'),
                (13, f'{len(reduced)-len(peer)} measurements removed'),
                (17, f'{len(peer)-len(final)} samples filtered out')]
    for index, text in expected:
        require(text in output(cells, index), f'Cell {index} expected {text}')
    require([len(s) for s in (raw, draws, positive, reduced, peer, final)]
            == [10938, 6220, 6198, 5602, 5555, 5545], 'Stage count')
    verify_models(cells, 15, interim)
    verify_models(cells, 19, models)
    verify_panels(models)
    saved = printed_rows(cells, 17)
    missing = set(peer).difference(final)
    removed = {i: r for i, r in enumerate(reduced) if r in missing}
    require(list(saved) == list(removed) and len(saved) == 10, 'Saved disagreement indices')
    for i, r in removed.items():
        x = r.formula.features
        actual = [*x, r.log, r.log-log10(x[0]), beta(r.temperature), r.k/1000, r.formula.identifier]
        np.testing.assert_allclose(actual, [*saved[i][:6], *saved[i][11:13], saved[i][-1]],
                                   rtol=0, atol=5.01e-7)
    return (raw, reduced, peer, final), interim, models, removed


def counts(stages, recipes):
    """Low observations and total observations at −20 °C, using the F21 cutoff."""
    result = []
    for records in stages:
        cold = [r for r in records if r.temperature == -20 and r.formula.recipe in recipes]
        result.append((sum(r.k < 1.25 for r in cold), len(cold)))
    return result


def render(archive, source=SOURCE):
    stages, interim, models, removed = replay(archive, source)
    require(counts(stages, ORIGINAL) == [(21, 36), (11, 15), (10, 12), (9, 9)]
            and counts(stages, SUBSTITUTED) == [(1, 26), (1, 15), (0, 14), (0, 14)],
            'Matched counts changed')
    tab = [group(s, lambda r: (r.formula, r.temperature)) for s in stages]
    disagreement = {r: i for i, r in removed.items()}
    out = io.StringIO()
    writer = csv.writer(out, lineterminator='\n')
    writer.writerow(('id', 'recipe', 'arm', 'S5_panel', 'S5_omitted_row_194',
                     'x_LiSalt', 'x_LiPF6', 'x_EC', 'x_PC', 'temperature_C',
                     'raw_n', 'reduced_n', 'peer_n', 'final_n',
                     'raw_low', 'reduced_low', 'peer_low', 'final_low',
                     'reduced_traces', 'peer_exclusions', 'fit_exclusions',
                     'fit_exclusion_cell17_indices', 'final_traces', 'final_k_mS_cm',
                     'final_min_C', 'below_final_min', 'interim_k_mS_cm', 'final_fit_k_mS_cm'))
    affected = {r.formula for r in removed.values()}
    for f in sorted(models, key=lambda k: k.identifier):
        arm = 'A' if f.recipe in ORIGINAL else 'B' if f.recipe in SUBSTITUTED else ''
        panel = PANELS[f.identifier][0] if f.identifier in PANELS else ''
        if not (arm or panel or f in affected):
            continue
        temps = sorted(t for q, t in tab[0] if q == f)
        tmin = min(t for q, t in tab[-1] if q == f)
        for t in temps:
            series = [g.get((f, t), []) for g in tab]
            _, reduced, peer, final = series
            lows = [sum(r.k < 1.25 for r in rows) if t == -20 else '' for rows in series]
            absent = [r for r in peer if r not in final]
            require(all(r in disagreement for r in absent), 'Missing removal index')
            preds = [1000 * 10**fit.predict(t) for fit in (interim[f], models[f])]
            writer.writerow((f.identifier, f.recipe, arm, panel, int(f == list(models)[194]),
                             *(f'{x:.8f}' for x in f.features), t,
                             *(len(v) for v in series), *lows,
                             ' '.join(r.trace for r in reduced),
                             ' '.join(r.trace for r in reduced if r not in peer),
                             ' '.join(r.trace for r in absent),
                             ' '.join(str(disagreement[r]) for r in absent),
                             ' '.join(r.trace for r in final),
                             ' '.join(f'{r.k:.6f}' for r in final),
                             tmin, int(t < tmin), *(f'{p:.6f}' for p in preds)))
    return out.getvalue()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive', type=Path, required=True)
    parser.add_argument('--source', type=Path, default=SOURCE)
    parser.add_argument('--output', type=Path, default=HERE / 'd3.csv')
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    result = render(args.archive, args.source).encode('ascii')
    if args.write:
        args.output.write_bytes(result)
    require(args.output.read_bytes() == result, 'Stale d3.csv')
    print('Verified 6220 draws, 22 nonpositive, 596 at −30, 47 peer and 10 fit removals.')
    print('Checked both 211-formulation fit series and the four S5 panels.')
    print('At −20 °C after D3: 9/9 low in A, 0/14 in B, no Y053 observations remain.')
