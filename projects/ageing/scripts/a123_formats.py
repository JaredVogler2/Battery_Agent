"""Optional A31 cycle-zero CSV and MATLAB check (NumPy and SciPy).

Anselma, Kollmeyer, Lempert and Zhao (2023), Borealis v1.1,
https://doi.org/10.5683/SP3/23MFNE (catalog CC BY-SA 4.0).
Only the three matched pairs are checked. Raw files stay outside git.
"""
import argparse
import csv
from pathlib import Path

import borealis


def files(manifest, folder, fetch):
    found = {}
    with manifest.open() as stream:
        for row in csv.DictReader(stream, delimiter='\t'):
            if '/Cycle 0/' not in row['name']:
                continue
            expected = row.pop('sha256')
            entry = {k: v if k == 'name' else int(v) for k, v in row.items()}
            source = entry['archive']
            path = borealis.path_for(folder, entry)
            if source in found or not path.resolve().is_relative_to(folder.resolve()):
                raise ValueError(f'Unexpected manifest entry {path}')
            if not fetch and not path.is_file():
                raise FileNotFoundError(f'{path} is missing. Use --fetch to retrieve it.')
            if borealis.get(folder, entry)['sha256'] != expected:
                raise ValueError(f'SHA-256 mismatch for {path}')
            found[source] = path
    if found.keys() != borealis.LENGTH.keys():
        raise ValueError(f'Expected one initial file per archive in {manifest}')
    return found


def compare(csv_path, mat_path):
    import numpy as np
    from scipy.io import loadmat

    if not mat_path.stem.endswith(' ' + csv_path.stem):
        raise ValueError(f'Test ID mismatch for {mat_path}')
    with csv_path.open(newline='') as stream:
        reader = csv.reader(stream)
        header = next(row for row in reader if row[:1] == ['Time Stamp'])
        next(reader)  # units
        rows = list(reader)
    data = loadmat(mat_path, simplify_cells=True)['meas']
    n = len(data['Time'])
    if len(rows) - n != 15 or n == 0:
        raise ValueError(f'Unexpected record counts for {csv_path}')
    fields = {'Voltage': 'Voltage', 'Current': 'Current',
              'Temperature': 'Battery_Temp_degC', 'Capacity': 'Ah'}
    for name, key in fields.items():
        col = header.index(name)
        if not np.array_equal([float(r[col]) for r in rows[15:]], data[key]):
            raise ValueError(f'Misaligned {name} in {csv_path}')
    if not np.array_equal(data['Voltage'] * data['Current'], data['Power']):
        raise ValueError(f'Unexpected power in {mat_path}')
    wh = header.index('WhAccu')
    energy = [float(r[wh]) for r in rows[15:]]
    if len(set(energy)) < 2 or not np.array_equal(data['Wh'], np.zeros(n)):
        raise ValueError(f'Expected changing CSV and all-zero MATLAB Wh in {mat_path}')
    print(f'{csv_path.name}  CSV rows {len(rows)}  MATLAB rows {n}  '
          f'CSV final WhAccu {energy[-1]:.4f} Wh  MATLAB Wh all zero')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--raw', type=Path, required=True, help='MATLAB download directory')
    parser.add_argument('--csv', type=Path, required=True, help='Borealis CSV directory')
    parser.add_argument('--fetch', action='store_true', help='download missing members only')
    args = parser.parse_args()
    mats = files(borealis.MANIFEST.with_name('a123_formats.tsv'), args.raw, args.fetch)
    tables = files(borealis.MANIFEST, args.csv, args.fetch)
    for archive in sorted(mats):
        compare(tables[archive], mats[archive])
    print('All four measured columns agree after omitting the first 15 CSV data rows.')
