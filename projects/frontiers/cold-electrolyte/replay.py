"""Reconstruct all archived lithium Arrhenius fits from data.zip without LECA.

Usage: python3 -B replay.py /path/to/data.zip
Requires NumPy. No downloaded source code or pickles are executed.
"""
from collections import Counter, defaultdict
from csv import DictReader
from io import TextIOWrapper
from math import log10
from pathlib import Path
import sys
from zipfile import ZipFile

import numpy as np

from extract import DEPOSITS, pin


def read(archive, member):
    with TextIOWrapper(archive.open('data/Li/' + member), encoding='utf8') as text:
        return list(DictReader(text))


def reconstruct(raw):
    # Four independent composition coordinates used by the notebook.
    grouped = defaultdict(lambda: defaultdict(list))
    excluded = 0
    for row in raw:
        p, f, e, m, c = (float(row[name + '_mmol']) for name in
                         ('LiPF6', 'LiFSI', 'EC', 'EMC', 'PC'))
        salt = p + f
        x = (salt / (salt + e + m + c), p / salt, e / (e + m), c / (e + m + c))
        sigma = float(row['conductivity'])
        if sigma <= 0:
            excluded += 1
        else:
            grouped[x][float(row['inverse temperature'])].append(sigma)

    rng = np.random.default_rng(42)
    counts = Counter()
    retained = []
    for x, readings in sorted(grouped.items()):
        beta = np.array(list(readings))
        celsius = tuple(sorted(round(1000 / b - 273.15) for b in beta))
        counts[celsius] += 1
        if len(beta) < 4:
            continue
        # Fit at the archived pivot directly, equivalent to shifting a fit
        # at 0 C. The scalar seed and draw order match the public algorithm.
        d = beta - 1000 / 333.15
        design = np.column_stack([np.ones_like(d), -d, -(d * d)])
        logs = [np.log10(np.asarray(v)) for v in readings.values()]
        values = np.array([[v[rng.choice(len(v), size=1, replace=False)[0]]
                            for v in logs] for _ in range(200)])
        coefs = np.linalg.lstsq(design, values.T, rcond=None)[0]
        log_error = np.log(np.mean(np.abs(design @ coefs - values.T)))
        if log_error <= -2.5:
            fit = coefs.mean(axis=1)
            fit[0] -= log10(x[0])
            retained.append((x, fit, log_error, celsius, readings))
    print(f'{len(raw)} rows, {excluded} nonpositive, {len(grouped)} groups, '
          f'{len(retained)} retained')
    print('Temperature grids before the fit cutoff', counts)
    return retained


def audit(path):
    pin(path, DEPOSITS[0])
    with ZipFile(path) as data:
        retained = reconstruct(read(data, 'raw/hts_data.csv'))
        published = read(data, 'processed/arrhenius_df.csv')
    if len(retained) != len(published) or len(retained) != 210:
        raise ValueError('Unexpected archive row count')
    fields = ['x_LiSalt', 'x_LiPF6', 'x_EC', 'x_PC', 'S0', 'S1', 'S2', 'log(MAE arrh fit)']
    old = np.array([[float(r[name]) for name in fields] for r in published])
    new = np.array([[*x, *fit, error] for x, fit, error, _, _ in retained])
    np.testing.assert_allclose(new, old, rtol=0, atol=1e-10)
    print('Max differences in S0, S1, S2, log(MAE)', abs(old - new).max(axis=0)[4:])
    print('row  FSI%     logMAE   rank      fit   nearest gap     lower     upper')
    for i in [70, 71, 73, 75, 77, 72, 74, 76, 78, 79]:
        x, coefs, error, temps, readings = retained[i]
        if temps != tuple(range(-30, 61, 10)):
            raise ValueError(f'Incomplete temperature grid in row {i}')
        d = 1000 / 253.15 - 1000 / 333.15
        fit = 1000 * x[0] * 10 ** (coefs[0] - d * coefs[1] - d * d * coefs[2])
        values = [v * 1000 for b, vals in readings.items() if
                  abs(1000 / b - 253.15) < 1e-6 for v in vals]
        rank = 1 + (new[:, -1] > error).sum()
        lower = max((v for v in values if v <= fit), default=float('nan'))
        upper = min((v for v in values if v >= fit), default=float('nan'))
        print(f'{i:3d} {100*(1-x[1]):6.2f} {error:10.6f} {rank:4d} {fit:10.6f} '
              f'{min(abs(v-fit) for v in values):10.6f} {lower:10.6f} {upper:10.6f}')


if __name__ == '__main__':
    audit(Path(sys.argv[1]))
