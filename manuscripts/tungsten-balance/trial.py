"""Compare a washed split with a matched unwashed split, one lot at a time."""
import argparse
import csv
from fractions import Fraction
from math import ceil, floor
from pathlib import Path

UNITS = ('g', 'mAh_g', 'Wh_kg')
FIELDS = ['id'] + [f'{stage}{error}_{unit}' for unit in UNITS
                   for stage in ('before', 'after') for error in ('', '_err')]


def bounds(row, stage, unit):
    value = Fraction(row[f'{stage}_{unit}'])
    radius = Fraction(row[f'{stage}_err_{unit}'])
    if radius < 0 or value < radius or (unit == 'g' and value == radius):
        raise ValueError(f'Invalid {stage} {unit} interval')
    return value - radius, value + radius


def compare(row):
    before, after = (bounds(row, s, 'g') for s in ('before', 'after'))
    y = after[0] / before[1], after[1] / before[0]
    differences = []
    for unit in UNITS[1:]:
        a, b = (bounds(row, s, unit) for s in ('before', 'after'))
        differences.append((y[0] * b[0] - a[1], y[1] * b[1] - a[0]))
    return y, *differences


def verdict(pair):
    return 'gain' if pair[0] > 0 else 'loss' if pair[1] < 0 else 'inconclusive'


def display(pair):
    def decimal(ticks):
        whole, part = divmod(abs(ticks), 10000)
        return ('-' if ticks < 0 else '') + f'{whole}.{part:04d}'
    lo, hi = pair
    return f'[{decimal(floor(lo*10000))}, {decimal(ceil(hi*10000))}]'


def read(path):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != FIELDS:
            raise ValueError('Use the exact column names and order in trial_example.csv')
        results = {}
        for row in reader:
            if None in row or any(not (v or '').strip() for v in row.values()):
                raise ValueError(f'Incomplete or extra fields at line {reader.line_num}')
            name = row['id'].strip()
            if name in results:
                raise ValueError(f'Duplicate id {name}')
            try:
                results[name] = compare(row)
            except (ValueError, ZeroDivisionError) as exc:
                raise ValueError(f'{name} at line {reader.line_num}. {exc}') from exc
        if not results:
            raise ValueError('No matched splits')
        return results


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('file', type=Path)
    try:
        samples = read(parser.parse_args().file)
    except (OSError, csv.Error, ValueError) as error:
        parser.error(str(error))
    for label, (y, q, e) in samples.items():
        print(f'{label}   dry yield {display(y)}')
        print(f'  Charge change (mAh/g input)    {display(q)}  {verdict(q)}')
        print(f'  Energy change (mWh/g input)    {display(e)}  {verdict(e)}')
