"""Sharp descriptive bounds for unknown grouping of the observed readings.

One layer means averaging readings within each group and giving the resulting
groups equal weight. Two layers also average groups within parent groups.
An unrestricted tree averages its children equally at every internal node.
Each reading occurs once in its own recipe. Endpoints over temperatures or
different outcomes can require different partitions. No independence is assumed.

Run python3 -B grouping.py to verify grouping.csv or add --write to rebuild.
"""
import argparse
import csv
import hashlib
import io
from dataclasses import astuple, dataclass, fields
from decimal import Decimal, localcontext
from fractions import Fraction
from functools import lru_cache
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[1] / 'projects/frontiers/cold-electrolyte/data/curves.csv'
DIGEST = 'de09167b8fafdb93bf34ecbf902128b2173ec576e0e4ee8218f164c047edb1ed'
GRID = tuple(range(-30, 61, 10))
CUT = Fraction(5, 4)
# Nominal mol% LiFSI, original code and count, substituted code and count.
PAIRS = ((0, 'Y055', 8, 'Y061', 4), (10, 'Y054', 8, 'Y060', 6),
         (50, 'Y053', 6, 'Y058', 6), (90, 'Y052', 6, 'Y057', 4),
         (100, 'Y051', 8, 'Y056', 6))


def require(ok, message):
    if not ok:
        raise ValueError(message)


def rational(value):
    """Preserve decimal observations and exact inputs. Reject nonfinite values."""
    if isinstance(value, bool):
        return Fraction(int(value))
    try:
        return Fraction(str(value))
    except (ValueError, ZeroDivisionError) as exc:
        raise ValueError(f'Not a finite number: {value!r}') from exc


def average(values):
    return sum(values, Fraction(0)) / len(values)


@dataclass(frozen=True)
class Bounds:
    direct: Fraction
    one_min: Fraction
    one_max: Fraction
    two_min: Fraction
    two_max: Fraction
    tree_min: Fraction
    tree_max: Fraction

    def __post_init__(self):
        require(all(isinstance(x, Fraction) for x in astuple(self)), 'Expected exact limits')
        require(self.tree_min <= self.two_min <= self.one_min <= self.direct
                <= self.one_max <= self.two_max <= self.tree_max, 'Non-nested limits')

    def __sub__(self, other):
        """Independent choices of grouping in the two recipes."""
        return Bounds(self.direct - other.direct,
                      self.one_min - other.one_max, self.one_max - other.one_min,
                      self.two_min - other.two_max, self.two_max - other.two_min,
                      self.tree_min - other.tree_max, self.tree_max - other.tree_min)


def equal_weight(items):
    items = list(items)
    require(bool(items), 'No contrasts')
    return Bounds(*(average(col) for col in zip(*(astuple(x) for x in items))))


def sizes(n, limit):
    """Unordered nonempty child sizes with total n."""
    if not n:
        yield ()
    for first in range(min(n, limit), 0, -1):
        for rest in sizes(n - first, first):
            yield (first, *rest)


@lru_cache(None)
def layouts(n, layers):
    """Distinct sorted leaf-weight vectors with at most this many group layers."""
    if not layers or n == 1:
        return ((Fraction(1, n),) * n,)
    vectors = set()
    for parts in sizes(n, n):
        for children in product(*(layouts(j, layers - 1) for j in parts)):
            weights = (x / len(parts) for child in children for x in child)
            vectors.add(tuple(sorted(weights, reverse=True)))
    require(all(sum(v) == 1 and len(v) == n and min(v) > 0 for v in vectors),
            'Invalid group weights')
    return tuple(sorted(vectors))


def one_minimum(values):
    """Sorted ascending. The first k−1 are singletons, the rest one group."""
    n = len(values)
    return min((sum(values[:k-1]) + average(values[k-1:])) / k for k in range(1, n+1))


def bounds(values):
    """Exact endpoints for one recipe with one to eight focal observations."""
    x = sorted(rational(v) for v in values)
    n = len(x)
    require(1 <= n <= 8, 'Expected 1 to 8 focal readings')
    # For any fixed tree, largest weights on smallest values minimize the mean.
    # In arbitrary depth, the k largest weights sum to at most 1−2^(-k) for
    # k<n. Splitting off one leaf at a time attains every such bound together.
    chain = tuple(Fraction(1, 2**min(j, n-1)) for j in range(1, n+1))

    def dot(v, w):
        return sum(a*b for a, b in zip(v, w, strict=True))

    rev = x[::-1]
    shapes = layouts(n, 2)
    return Bounds(average(x), one_minimum(x), -one_minimum([-v for v in rev]),
                  min(dot(x, w) for w in shapes), max(dot(rev, w) for w in shapes),
                  dot(x, chain), dot(rev, chain))


def load(source=SOURCE):
    """Verify the pinned extract and recover the 62 focal records by composition."""
    raw = Path(source).read_bytes()
    require(hashlib.sha256(raw).hexdigest() == DIGEST, 'Unexpected curves.csv hash')
    groups = {r: [] for _, a, _, b, _ in PAIRS for r in (a, b)}
    rows = csv.DictReader(io.StringIO(raw.decode('utf-8')))
    seen = set()
    for row in rows:
        if not row['trace'].startswith('Y'):
            continue
        ec, pc, emc, pf, fs = (rational(row[key + '_g'])
                               for key in ('EC', 'PC', 'EMC', 'LiPF6', 'LiFSI'))
        solvent = ec + pc + emc
        npf, nfs = 1000*pf / rational('151.904'), 1000*fs / rational('187.06')
        if not Fraction(4, 5) <= (npf + nfs) / solvent <= Fraction(6, 5):
            continue
        composition = (100*ec/solvent, 100*pc/solvent, 100*emc/solvent, 100*nfs/(npf+nfs))
        for share, a, _, b, _ in PAIRS:
            for recipe, dose in ((a, 0), (b, 7)):
                target = (70-dose, dose, 30, share)
                if max(abs(v-z) for v, z in zip(composition, target)) > 1:
                    continue
                require(row['recipe'] == recipe and row['trace'] not in seen,
                        'Conflict in recipe assignment')
                seen.add(row['trace'])
                readings = {t: rational(row[f'k{t}']) for t in GRID}
                require(min(readings.values()) > 0, 'Nonpositive focal value')
                groups[recipe].append(readings)
    for _, a, na, b, nb in PAIRS:
        require((len(groups[a]), len(groups[b])) == (na, nb), 'Focal count mismatch')
    return groups


def decimal_text(x):
    with localcontext() as context:
        context.prec = 40
        return format(Decimal(x.numerator) / Decimal(x.denominator), '.12f')


def render(source=SOURCE):
    """Return CSV text. Low fractions are on [0,1]. All changes favor B when positive."""
    groups = load(source)
    out = io.StringIO()
    writer = csv.writer(out, lineterminator='\n')
    writer.writerow(('endpoint', 'temperature_C', 'scope', 'FSI_mol_pct', 'recipe_A',
                     'recipe_B', 'n_A', 'n_B', 'quantity', *(f.name for f in fields(Bounds))))
    for endpoint, t in [('fraction_low', -20), *(('k_mS_cm', t) for t in GRID)]:
        low = endpoint == 'fraction_low'
        direction = 'A_minus_B' if low else 'B_minus_A'
        contrasts = []

        def write(scope, share, a, b, na, nb, label, result):
            writer.writerow((endpoint, t, scope, share, a, b, na, nb, label,
                             *(decimal_text(v) for v in astuple(result))))

        for share, a, na, b, nb in PAIRS:
            left, right = (bounds(int(r[t] < CUT) if low else r[t] for r in groups[rid])
                           for rid in (a, b))
            contrast = left - right if low else right - left
            contrasts.append(contrast)
            write('recipe', share, a, '', na, '', 'A', left)
            write('recipe', share, '', b, '', nb, 'B', right)
            write('pair', share, a, b, na, nb, direction, contrast)
        write('equal_salt', '', '', '', sum(z[2] for z in PAIRS), sum(z[4] for z in PAIRS),
              direction, equal_weight(contrasts))
    return out.getvalue()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, default=SOURCE)
    parser.add_argument('--output', type=Path, default=HERE / 'grouping.csv')
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    data = render(args.source).encode('ascii')
    if args.write:
        args.output.write_bytes(data)
    require(args.output.read_bytes() == data, 'Stale grouping table')
    print('Checked grouping bounds for 62 observations, 10 recipes and 5 salt pairs.')
