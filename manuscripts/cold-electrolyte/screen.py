"""Distribution report for a single temperature and a chosen lower threshold.

  python3 -B -S screen.py incoming.csv --cut 1.25 > report.csv

Input columns are recipe, reading_id and k_mS_cm. Include one temperature
and one defined exposure. Preserve raw and censored records separately.
This diagnostic refuses nonpositive, missing or censored values.
"""
import argparse
import csv
from decimal import Decimal, InvalidOperation, localcontext
from fractions import Fraction
from statistics import median
import sys

FIELDS = ('recipe', 'reading_id', 'k_mS_cm')


def positive(x):
    try:
        x = Decimal(str(x))
    except InvalidOperation as e:
        raise ValueError(f'Invalid measurement or cutoff {x!r}') from e
    if not x.is_finite() or x <= 0:
        raise ValueError(f'Expected a finite, positive number. Review {x!r}')
    return Fraction(x)


def number(x, exact=False):
    """Keep every input digit for the threshold and order statistics."""
    with localcontext() as context:
        context.prec = (len(str(abs(x.numerator)))+x.denominator.bit_length()+1
                        if exact else 12)
        return str(Decimal(x.numerator) / Decimal(x.denominator))


def summary(recipe, readings, cut):
    """Exact comparisons and endpoints. Derived means and ratios use 12 digits."""
    v = sorted(readings)
    if not v or min(v) <= 0 or cut <= 0:
        raise ValueError('Positive readings and cutoff required')
    n = len(v)
    low = sum(x < cut for x in v)
    gap, idx = max(((v[i]/v[i-1], i) for i in range(2, n-1)), default=(None, None))
    return dict(recipe=recipe, cutoff=number(cut, True), n=n, low=low, other=n-low,
                mixed=int(0 < low < n), repeated_mixed=int(min(low, n-low) >= 2),
                min_errors=min(low, n-low), minimum=number(v[0], True),
                second=number(v[1], True) if n >= 4 else '',
                penultimate=number(v[-2], True) if n >= 4 else '',
                maximum=number(v[-1], True), mean=number(sum(v)/n), median=number(median(v)),
                max_over_min=number(v[-1]/v[0]),
                max_low=number(v[low-1], True) if low else '',
                min_other=number(v[low], True) if low < n else '',
                repeated_gap=number(gap) if gap else '',
                gap_lower_count=idx if idx else '', gap_upper_count=n-idx if idx else '')


def report(handle, cutoff):
    cut = positive(cutoff)
    reader = csv.DictReader(handle)
    if not reader.fieldnames or sorted(reader.fieldnames) != sorted(FIELDS):
        raise ValueError('Use exactly these columns: '+', '.join(FIELDS))
    groups, seen = {}, set()
    for i, row in enumerate(reader, 2):
        if None in row or any(not (v or '').strip() for v in row.values()):
            raise ValueError(f'Incomplete or extra fields at record {i}')
        key, ident, value = (row[field].strip() for field in FIELDS)
        if (key, ident) in seen:
            raise ValueError(f'Repeated reading_id for {key} at record {i}')
        seen.add((key, ident))
        groups.setdefault(key, []).append(positive(value))
    if not groups:
        raise ValueError('Empty dataset')
    return [summary(key, groups[key], cut) for key in sorted(groups)]


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('input', type=argparse.FileType('r', encoding='utf-8-sig'))
    cli.add_argument('--cut', required=True, help='strictly below this level in mS/cm')
    args = cli.parse_args()
    with args.input as f:
        rows = report(f, args.cut)
    writer = csv.DictWriter(sys.stdout, list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
