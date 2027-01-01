"""Screen US first claims in the repository's pinned 2005–2025 archive."""
import argparse
import csv
import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
import re

TERMS = {
 'cyclics': (r'\b(?:ethylene[ -]?carbonate|ec)\b',r'\b(?:propylene[ -]?carbonate|pc)\b',r'\b(?:(?:ethyl[ -]?methyl|methyl[ -]?ethyl)[ -]?carbonate|emc|mec)\b',r'carbonat|electroly|batter'),
 'cold': (r'carbonate',r'electroly|batter',r'freez|frozen|thaw|super[ -]?cool|liquidus|solidification|low[ -]?temperature|cold |subzero'),
 'thermal': (r'electroly|batter',r'conductiv|impedance',r'freez|frozen|thaw|super[ -]?cool|liquidus|solidification|below zero|subzero'),
 'test': (r'electroly',r'(?:electrolyt\w*|ionic)\s+conductivit|conductivit\w*\s+of\s+(?:(?:the|an?)\s+)?electrolyt',r'(?:temperature|degrees? [cf]\b|°c)',r'ratio\b|difference|slope|compar\w+|threshold'),
 'balance': (r'(?:redox[ -]flow|flow[ -]batter|flow[ -]cell|flow[ -]electrochemical)', r'state[ -]of[ -]charge|\bsoc\b|rebalanc|imbalanc|oxidation state|charge balance|valence|concentration difference'),
 'profile': (r'(?:redox[ -]flow|flow[ -]batter|flow[ -]cell)', r'capacit|charg(e|ing)', r'(?:volume|reservoir|tank|half[ -]?cell|anolyte|catholyte)', r'(?:sensor|measur|threshold|limit|monitor|estim|calculat|determin)'),
 'booster': (r'flow batter|redox flow', r'solid (?:active|energy)|solid [a-z ]{0,19}material|reservoir [a-z ]{0,13}solid|prussian|targeting|hexacyanoferrate|mediator|immobiliz'),
}
RE = {name: tuple(re.compile(t) for t in terms) for name, terms in TERMS.items()}
HERE = Path(__file__).resolve().parent
COARSE = 'carbonat|electroly|batter|redox[ -]flow|flow[ -]cell|flow[ -]electrochemical'


def hits(text):
    t = text.lower()
    return [k for k, tests in RE.items() if all(r.search(t) for r in tests)]


def rows(path):
    with path.open(encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def screen(source, output):
    import duckdb
    records, counts = [], []
    with duckdb.connect() as db:
        db.execute("SET threads=2; SET memory_limit='450MB'")
        for ref in rows(HERE.parent / 'sources.csv'):
            year = int(ref['grant_file'])
            path = source / f'claims_{year}.parquet'
            with path.open('rb') as f:
                if hashlib.file_digest(f, 'sha256').hexdigest() != ref['sha256']:
                    raise ValueError(f'Input changed in {year}')
            counts_by_rule = {k: 0 for k in TERMS}
            sql = ("SELECT patent_id, claim_text FROM read_parquet(?) "
                   "WHERE regexp_matches(lower(claim_text), ?)")
            claims = db.execute(sql, [str(path), COARSE]).fetchall()
            for number, claim in claims:
                tags = hits(claim)
                if tags:
                    for tag in tags:
                        counts_by_rule[tag] += 1
                    digest = hashlib.sha256(claim.encode()).hexdigest()
                    records.append([year, number, ' '.join(tags), digest, claim])
            counts.append([year, int(ref['rows']), len(claims), *counts_by_rule.values()])
            print(year, len(claims), counts_by_rule, flush=True)
    for name, cols, data in [
        ('counts', ['file_year', 'all', 'coarse_filter', *TERMS], counts),
        ('hits', ['file_year', 'patent_id', 'rules', 'claim_sha256', 'text'], sorted(records)),
    ]:
        path = output / (name+'.csv')
        with path.open('w', encoding='utf-8', newline='') as f:
            writer = csv.writer(f, lineterminator='\n')
            writer.writerow(cols)
            writer.writerows(data)
        if path.read_bytes() != (HERE / path.name).read_bytes():
            raise ValueError('Replay differs in '+path.name)


def verify():
    records = rows(HERE / 'hits.csv')
    counts = rows(HERE / 'counts.csv')
    refs = rows(HERE.parent / 'sources.csv')
    if len(records) != 216 or len({r['patent_id'] for r in records}) != 216:
        raise ValueError('Hit count changed')
    for r in records:
        if (hashlib.sha256(r['text'].encode()).hexdigest() != r['claim_sha256']
            or hits(r['text']) != r['rules'].split()
            or not re.search(COARSE, r['text'].lower())):
            raise ValueError(r['patent_id'])
    for c, ref in zip(counts, refs, strict=True):
        if c['file_year'] != ref['grant_file'] or c['all'] != ref['rows']:
            raise ValueError('Sources changed')
        for term in TERMS:
            found = sum(term in r['rules'].split() for r in records if r['file_year'] == c['file_year'])
            if found != int(c[term]):
                raise ValueError((ref['grant_file'], term))
    totals = [sum(int(c[k]) for c in counts) for k in ['all', 'coarse_filter', *TERMS]]
    if totals != [5291756, 118359, 68, 7, 12, 11, 75, 36, 29]:
        raise ValueError(totals)
    print('Verified stored texts, rules and yearly tallies for 216 US grants')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, help='pinned annual Parquet files for a full replay')
    args = parser.parse_args()
    verify()
    if args.source:
        with TemporaryDirectory() as tmp:
            screen(args.source, Path(tmp))
        print('Complete first-claim replay matches the archived files')
