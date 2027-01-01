"""Rebuild the conductivity extract and fit parameters from pinned deposits."""
import argparse
import csv
from decimal import Decimal
from hashlib import file_digest, sha256
import io
from statistics import median
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import Request, urlopen
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
DEPOSITS = (
    ('18429013', 'data.zip', 138291719,
     '913859490f6d4fc3c0c74b57bd96445fa25a3b55ba575f5936998fab1ba77612'),
    ('7244939', 'Conductivtiy_experiment.csv', 39235727,
     '22b3445590b2d3a5c3ce48c9f784ca8af795dc66181eb0efc347efe31849c994'),
)
GRID = tuple(range(-30, 61, 10))
EXTRA = (25, 26, 27, 70)
SPECIES = ('EC', 'PC', 'EMC', 'LiPF6', 'LiFSI')
MASS = tuple(s + '_g' for s in SPECIES)
MOLES = tuple(s + '_mmol' for s in SPECIES)
FIELDS = ('trace', 'recipe', 'experiment_id', 'first_record', 'last_record',
          *MASS, *MOLES, *(f'k{t}' for t in sorted(GRID + EXTRA)))


def require(truth, detail):
    if not truth:
        raise ValueError(detail)


def pin(path, deposit):
    with path.open('rb') as f:
        require(path.stat().st_size == deposit[2] and
                file_digest(f, 'sha256').hexdigest() == deposit[3],
                f'Unexpected data for {path}. Check the version and SHA-256.')


def download(base, deposit):
    record, name, size, _ = deposit
    path = base / name
    link = f'https://zenodo.org/api/records/{record}/files/{name}/content'
    with urlopen(Request(link, headers={'User-Agent': 'Battery-Agent/replay'}), timeout=240) as r:
        with path.open('xb') as out:
            while chunk := r.read(1024**2):
                require(out.tell() + len(chunk) <= size, 'Download larger than pinned file')
                out.write(chunk)
    return path


def primary(raw):
    rows = csv.DictReader(io.StringIO(raw.decode('utf-8-sig')))
    for i, r in enumerate(rows, start=2):
        t = 1000 / float(r['inverse temperature']) - 273.15
        require(abs(t - round(t)) < 1e-6, (i, t))
        yield (i, '', round(t), tuple(r[c] for c in MASS),
               tuple(r[c] for c in MOLES), r['conductivity'])


def challenge(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        rows = csv.DictReader(f, delimiter=';')
        require([next(rows)['label'] for _ in range(2)] == ['symbol', 'unit'], 'Header')
        for i, r in enumerate(rows, start=4):
            t = Decimal(r['temperature'])
            require(int(t) == t and r['experimentID'], (i, t))
            masses = (r['EC'], r['PC'], r['EMC'], r['LiPF_6'], '0')
            yield i, r['experimentID'], int(t), masses, ('',)*5, r['EIS_conductivity']


def pack(src, records):
    """Respect contiguous blocks. Never pair independent sorts at each temperature."""
    recipes, seen = {}, set()
    count = 0
    row = None

    def finish():
        allowed = (GRID, tuple(sorted(GRID + EXTRA))) if src == 'Y' else (GRID, GRID[1:])
        require(tuple(temps) in allowed, (row['trace'], temps))
        return row

    for i, key, t, masses, moles, raw in records:
        begins = (row is None or (src == 'Y' and t == -30)
                  or (src == 'R' and key != row['experiment_id']))
        if begins:
            if row is not None:
                yield finish()
            if key:
                require(key not in seen, f'Noncontiguous experiment {key}')
                seen.add(key)
            count += 1
            identity = tuple(map(Decimal, masses))
            recipe = recipes.setdefault(identity, f'{src}{len(recipes)+1:03}')
            row = dict(zip(FIELDS, (f'{src}{count:04}', recipe, key, i, i, *masses, *moles)))
            inputs, temps = (masses, moles), []
        require((masses, moles) == inputs and t not in temps, f'Mixed trace at {i}')
        temps.append(t)
        row['last_record'] = i
        row[f'k{t}'] = format(Decimal(raw) * 1000, 'f')
    if row is not None:
        yield finish()


def sodium_scope(z):
    """Document a scope exclusion. Use raw recipe medians without a sign filter."""
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator='\n')
    writer.writerow(('generation', 'recipes', 'median_ratio_k_minus30_to_minus20'))
    for g in range(3):
        data = z.read(f'data/Na/raw/hts_data_gen{g}.csv')
        groups = {}
        for r in csv.DictReader(io.StringIO(data.decode('utf-8-sig'))):
            masses = tuple(Decimal(x) for k, x in r.items() if k.endswith('_g'))
            t = round(1000/float(r['inverse temperature']) - 273.15)
            groups.setdefault(masses, {}).setdefault(t, []).append(float(r['conductivity']))
        ratios = [median(v[-30])/median(v[-20]) for v in groups.values()]
        writer.writerow((g, len(groups), format(median(ratios), '.9g')))
    return buf.getvalue().encode('ascii')


def build(archive, external):
    pin(archive, DEPOSITS[0])
    pin(external, DEPOSITS[1])
    with ZipFile(archive) as z:
        data = z.read('data/Li/raw/hts_data.csv')
        fit = z.read('data/Li/processed/arrhenius_df.csv')
        scope = sodium_scope(z)
    require(sha256(data).hexdigest() ==
            'e6f984584e477c466b10da380eb9b6a47b66f957e93a9d5ef20bb7a794e20120',
            'Li CSV changed')
    out = io.StringIO()
    w = csv.DictWriter(out, FIELDS, lineterminator='\n')
    w.writeheader()
    for label, raw, expected in [('Y', primary(data), (1085, 210, 10938)),
                                 ('R', challenge(external), (504, 109, 5035))]:
        rows = list(pack(label, raw))
        totals = (len(rows), len({r['recipe'] for r in rows}),
                  sum(r['last_record'] - r['first_record'] + 1 for r in rows))
        require(totals == expected, totals)
        w.writerows(rows)
    return {'curves.csv': out.getvalue().encode('ascii'), 'sodium_scope.csv': scope,
            'published_fits.csv': fit.replace(b'\r\n', b'\n')}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument('--archives', nargs=2, type=Path, metavar=('ZIP', 'CSV'))
    source.add_argument('--download', action='store_true')
    parser.add_argument('--write', action='store_true', help='replace extracts after verification')
    args = parser.parse_args()
    with TemporaryDirectory() as tmp:
        paths = args.archives or [download(Path(tmp), d) for d in DEPOSITS]
        tables = build(*paths)
    for name, data in tables.items():
        dest = HERE / 'data' / name
        if args.write:
            dest.write_bytes(data)
        require(dest.read_bytes() == data, f'{name} differs from archive replay')
        print(name, sha256(data).hexdigest())
    print('Both deposits verified, 15,973 readings.')


if __name__ == '__main__':
    main()
