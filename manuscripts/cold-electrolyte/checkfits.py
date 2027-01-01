"""Independent QR replay of three lithium preprocessing schemes at -20 C.

    python3 -B checkfits.py data.zip [--support /path/to/support.csv]

Requires Python 3.10 or later and NumPy. Inputs are the Fischer et al. data
ZIP (Zenodo 18429013) and this study's pinned reference table. No local project modules, converted
readings, external Python code or pickles are loaded. The initial density
screen's zero removals are taken from the notebooks (Zenodo 20748573).
Uses scalar one-observation draws, QR regression in log10(mS/cm) with the
target temperature as origin, and ratio-power tests for both D3 boundaries.
"""
import argparse
from collections import defaultdict
import csv
from hashlib import sha256
from io import TextIOWrapper
from itertools import combinations
from math import log10
from pathlib import Path
from zipfile import ZipFile

import numpy as np

ZIP_SHA = '913859490f6d4fc3c0c74b57bd96445fa25a3b55ba575f5936998fab1ba77612'
SUPPORT_SHA = '74d62e5974b3aec85771be4b9c2bcbcc4aee538021d778e10d9c6d8074895ee4'
SPECIES = ('LiPF6', 'LiFSI', 'EC', 'EMC', 'PC')
SCHEMES = ('D1', 'D2', 'D3')
TARGET = -20
CUT = 1.25


def require(condition, message):
    if not condition:
        raise ValueError(message)


def pin(path, expected):
    digest = sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1024*1024), b''):
            digest.update(chunk)
    require(digest.hexdigest() == expected, f'Unexpected SHA-256 for {path}')


def read_data(path):
    groups = defaultdict(lambda: defaultdict(list))
    mass_ids, metadata = {}, {}
    with ZipFile(path) as z:
        with TextIOWrapper(z.open('data/Li/raw/hts_data.csv'), encoding='utf8') as source:
            for row in csv.DictReader(source):
                key = tuple(float(row[k+'_mmol']) for k in SPECIES)
                grams = tuple(float(row[k+'_g']) for k in SPECIES)
                name = mass_ids.setdefault(grams, f'Y{len(mass_ids)+1:03d}')
                p, f, *solvent = grams
                molality = 1000*(p/151.904 + f/187.060)/sum(solvent)
                label = (name, int(.80 <= molality <= 1.20))
                require(metadata.setdefault(key, label) == label, 'Conflicting mass labels')
                t = 1000/float(row['inverse temperature']) - 273.15
                require(abs(t-round(t)) < 1e-6, 'Off-grid temperature')
                groups[key][round(t)].append(1000*float(row['conductivity']))
        with TextIOWrapper(z.open('data/Li/processed/arrhenius_df.csv'), encoding='utf8') as fits:
            published = list(csv.DictReader(fits))
    require((len(groups), len(mass_ids), len(published)) == (211, 210, 210), 'Group totals')
    raw, features, labels = {}, {}, {}
    for j, key in enumerate(sorted(groups), 1):
        p, f, e, m, c = key
        features[j] = ((p+f)/sum(key), p/(p+f), e/(e+m), c/(e+m+c))
        labels[j], raw[j] = metadata[key], groups[key]
    require(len(set(features.values())) == 211, 'Repeated model features')
    require([j for j in raw if labels[j][0] == 'Y016'] == [98, 99], 'Y016 metadata')
    return raw, features, labels, published


def size(data):
    return sum(len(v) for r in data.values() for v in r.values())


def inputs(raw):
    positive, reduced = {}, {}
    selected = bad = cold = 0
    for j, readings in raw.items():
        # D1 retains first-occurrence temperature order from the original CSV.
        positive[j] = {t: [x for x in v if x > 0] for t, v in readings.items()}
        reduced[j] = {}
        # The group sampler resets the legacy seed at every setpoint.
        for t in sorted(readings, reverse=True):
            chosen = np.random.RandomState(42).permutation(readings[t])[:3]
            good = [x for x in chosen if x > 0]
            selected += len(chosen)
            bad += len(chosen)-len(good)
            if t == -30:
                cold += len(good)
            else:
                reduced[j][t] = good
    require((size(raw), size(positive), selected, bad, cold, size(reduced)) ==
            (10938, 10897, 6220, 22, 596, 5602), 'Input selection changed')
    return positive, reduced


def fit(data, order, draws):
    rng = np.random.default_rng(42)
    results = {}
    for j in order:
        logs = {t: np.log10(v) for t, v in data[j].items() if v}
        require(len(logs) >= 4, f'Too few setpoints in {j}')
        d = np.array([1000/(t+273.15) - 1000/(TARGET+273.15) for t in logs])
        x = np.column_stack([np.ones_like(d), d, d*d])
        y = np.array([[v[rng.choice(len(v), size=1, replace=False)[0]]
                       for v in logs.values()] for _ in range(draws)]).T
        q, r = np.linalg.qr(x)
        coef = np.linalg.solve(r, q.T @ y)
        avg = coef.mean(axis=1)
        error = np.log(np.abs(x @ coef - y).mean())
        results[j] = (dict(zip(logs, x @ avg)), float(10**avg[0]), float(error))
    return results


def screen(reduced, interim):
    """Use positive-ratio inequalities, measuring margins in log10 units."""
    final = {}
    peer_gap = residual_gap = float('inf')
    n_peer = 0
    for j, group in reduced.items():
        final[j] = {}
        for t, v in group.items():
            keep = set(range(len(v))) if len(v) == 1 else set()
            for a, b in combinations(range(len(v)), 2):
                ratio = max(v[a], v[b])/min(v[a], v[b])
                peer_gap = min(peer_gap, abs(log10(ratio) - .10))
                if ratio**10 <= 10:
                    keep.update((a, b))
            n_peer += len(keep)
            final[j][t] = []
            for i in sorted(keep):
                pred = 10**interim[j][0][t]
                ratio = max(v[i]/pred, pred/v[i])
                residual_gap = min(residual_gap, abs(log10(ratio) - .15))
                if ratio**20 < 1000:  # 20 * 0.15 = 3
                    final[j][t].append(v[i])
    require((n_peer, size(final)) == (5555, 5545), 'Screen totals')
    require(not final[132][TARGET] and len(final[133][TARGET]) == 3, 'Focal support')
    np.testing.assert_allclose([peer_gap, residual_gap],
                               [.0006829478638896, .0008934214448658], rtol=0, atol=1e-12)
    return final, peer_gap, residual_gap


def archive_check(models, features, published):
    kept = [j for j in models if models[j][2] <= -2.5]
    d = 1000/(273.15+TARGET) - 1000/333.15
    for j, row in zip(kept, published, strict=True):
        coords = [float(row[k]) for k in ('x_LiSalt', 'x_LiPF6', 'x_EC', 'x_PC')]
        np.testing.assert_allclose(coords, features[j], rtol=0, atol=1e-12)
        a, b, c = (float(row[k]) for k in ('S0', 'S1', 'S2'))
        k = 1000*coords[0]*10**(a-b*d-c*d*d)
        np.testing.assert_allclose(models[j][1:], [k, float(row['log(MAE arrh fit)'])],
                                   rtol=0, atol=1e-11)


def support_check(path, raw, labels, datasets, fits):
    """Check all fields, including out-of-band records and rejected fits."""
    with path.open(encoding='ascii', newline='') as f:
        rows = list(csv.DictReader(f))
    expected = {(int(row['id']), row['scheme']): row for row in rows}
    require(len(expected) == len(rows) == 633, 'Missing or duplicate reference records')
    max_k = max_error = 0.0
    for scheme, data, curves in zip(SCHEMES, datasets, fits, strict=True):
        for j, (_, k, error) in curves.items():
            ref = expected[j, scheme]
            name, band = labels[j]
            original, retained = raw[j][TARGET], data[j][TARGET]
            t = [a for a in data[j] if data[j][a]]
            fields = dict(recipe=name, in_mass_band=band, fit_pass=int(error <= -2.5),
                          n_raw=len(original), n_nonpositive=sum(v <= 0 for v in original),
                          n_raw_low=sum(v < CUT for v in original),
                          raw_mixed=int(min(original) < CUT <= max(original)),
                          n_retained=len(retained), n_retained_low=sum(v < CUT for v in retained),
                          retained_mixed=int(bool(retained) and min(retained) < CUT <= max(retained)),
                          Tmin_C=min(t), Tmax_C=max(t),
                          extrapolated=int(not min(t) <= TARGET <= max(t)),
                          outside_raw_range=int(not min(original) <= k <= max(original)))
            for field, value in fields.items():
                require(ref[field] == str(value), f'{name} {scheme} differs at {field}')
            np.testing.assert_allclose([min(original), max(original)],
                                       [float(ref['raw_min']), float(ref['raw_max'])],
                                       atol=5.1e-10, rtol=0)
            max_k = max(max_k, abs(k-float(ref['prediction_mS_cm'])))
            max_error = max(max_error, abs(error-float(ref['log_error'])))
    # The two reference columns are rounded to twelve significant digits.
    require(max(max_k, max_error) < 5.2e-12, 'Reference prediction or log error differs')
    return max_k, max_error


def ranks(fits, labels):
    failures = [{j for j in curves if curves[j][2] > -2.5} for curves in fits]
    require(failures == [{210}, {210}, set()] and labels[210][0] == 'Y206', 'Fit cutoff')
    common = sorted(set(labels).difference(*failures))
    unique = [j for j in common if labels[j][0] != 'Y016']
    require(len(common) == 210 and len(unique) == 208, 'Common fit scope')
    closest = float('inf')
    for curves in fits:
        ks = sorted(curves[j][1] for j in common)
        closest = min(closest, min(b-a for a, b in zip(ks, ks[1:])))
    require(closest > 5.3e-5, 'Near-tie margin changed')
    def switches(ids, a, b):
        return sum((fits[a][i][1]-fits[a][j][1]) * (fits[b][i][1]-fits[b][j][1]) < 0
                   for i, j in combinations(ids, 2))
    require([switches(common, a, b) for a, b in combinations(range(3), 2)] ==
            [446, 640, 428], 'Rank changes')
    require(switches(unique, 0, 2) == 637, 'Rank changes excluding Y016')
    return closest


def verify(archive, support):
    pin(archive, ZIP_SHA)
    pin(support, SUPPORT_SHA)
    raw, features, labels, published = read_data(archive)
    order = sorted(raw, key=features.get)
    positive, reduced = inputs(raw)
    interim = fit(reduced, order, 50)
    final, peer_gap, residual_gap = screen(reduced, interim)
    datasets = (positive, reduced, final)
    fits = [fit(d, order, n) for d, n in zip(datasets, (200, 200, 50), strict=True)]
    archive_check(fits[0], features, published)
    max_k, max_error = support_check(support, raw, labels, datasets, fits)
    closest = ranks(fits, labels)
    diffs = [curves[133][1]-curves[132][1] for curves in fits]
    np.testing.assert_allclose(diffs, [.728899737, .480066378, -.303941317], atol=5e-10, rtol=0)
    print('Verified both SHA-256 hashes, 210 published D1 fits and all 633 support rows.')
    print(f'Maximum differences from support.csv were {max_k:.5g} mS/cm and {max_error:.5g} in log error.')
    print(f'Minimum log10 distances from the peer and residual cutoffs were {peer_gap:.9f} and {residual_gap:.9f}.')
    print('At -20 C, Y058 minus Y053 in D1, D2 and D3 was ' +
          ', '.join(f'{v:+.6f}' for v in diffs) + ' mS/cm.')
    print(f'The smallest pair gap within any scheme was {closest:.8g} mS/cm among common fits.')
    print('D1 to D3 changed 640/21945 pair orders, or 637/21528 excluding both Y016 groups.')


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('archive', type=Path, help='data.zip from Zenodo 18429013')
    cli.add_argument('--support', type=Path, default=Path(__file__).resolve().with_name('support.csv'))
    args = cli.parse_args()
    verify(args.archive, args.support)
