"""Build a review ZIP or verify every entry with --check. No Git required."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
F21 = ROOT / 'projects/frontiers/cold-electrolyte'
ARCHIVE = HERE / 'review-package.zip'
DIGEST = HERE / 'review-package.zip.sha256'
PAPER = """
README.md REPRODUCE.md literature.md validation.md verification.md reproduction.txt references.bib
article.pdf article.tex supplement.pdf supplement.tex style.tex build.py bundle.py
figures.py figures/readings.pdf figures/reversal.pdf figures/reversal.png
figures/sensitivity.pdf figures/thresholds.pdf
reproduce.py test_audit.py test_grouping.py test_holdout.py test_sources.py
audit.py averaged.py checkfits.py d3.py factorial.py grouping.py holdout.py planning.py
priority.py screen.py setpoint.py support.py
averaged.csv context.csv d3.csv factorial.csv focal.csv grouping.csv paired-template.csv
planning.csv rank-plan.json ranking.csv reversals.csv rules.csv schemes.csv screen.csv
setpoint.csv subsets.csv support.csv thresholds.csv tolerance.csv tradeoffs.csv triples.csv
"""
PROJECT = """
README.md REPRODUCE.md SOURCES.md analysis.md data/MIT.md data/README.md
data/curves.csv data/published_fits.csv data/sodium_scope.csv equilibrium.md
equilibrium.py experiment.md extract.py independent.py pairing.md pairing.py
replay.py splits.svg study.py test_electrolyte.py trial.py
"""
TABLES = """
absolute_gaps activity_targets allocation backgrounds classification contrasts
equilibrium fits gaps joint margins normalization pairings persistence pilot_template
planning recipes replicates resampling transfer
"""
INTRO = """Filtering can reverse low-temperature conductivity rankings in lithium electrolytes
Draft for independent scientific review, 1 January 2027.

Start with manuscripts/cold-electrolyte/article.pdf, especially Figure 2.
Then see supplement.pdf (S3, S4, S10), literature.md and validation.md there.
The separate projects/frontiers/cold-electrolyte directory holds the converted
data and original analyses, with credits and licences in data/README.md.

Extract the whole archive. From the directory containing this file run
  python3 -B -S manuscripts/cold-electrolyte/reproduce.py --tests
Python 3.11+ suffices for the standard-library checks. See REPRODUCE.md for
the NumPy fits, optional original data replay, PDF build and manifest checks.
Reviewers can verify the extracted files with sha256sum -c SHA256SUMS.

Original measurements by Yan et al. https://doi.org/10.1039/D3TA06249J
Released by Fischer et al. https://doi.org/10.5281/zenodo.18429013 (MIT).
Processing comparison https://doi.org/10.5281/zenodo.20748573 (CC BY 4.0).
Other data by Rahmanian et al. https://doi.org/10.5281/zenodo.7244939 (CC BY 4.0).
We converted units, grouped published records, reconstructed alternative fits
and derived new comparisons. The original investigators have not endorsed this.
No new experimental results. Proposed worksheets are blank. OpenAI Codex and
parallel agents contributed extensively to analysis, code, plots and drafting.
Human verification, publication priority and authorship remain open.

https://github.com/JaredVogler2/Battery_Agent/tree/main/manuscripts/cold-electrolyte
"""


def files():
    yield from (HERE/p for p in PAPER.split())
    yield from (F21/p for p in PROJECT.split())
    yield from (F21/'results'/(t+'.csv') for t in TABLES.split())


def items():
    entries = {'START-HERE.txt':INTRO.encode()}
    for path in files():
        name = path.resolve().relative_to(ROOT).as_posix()
        if name in entries or path.is_symlink():
            raise ValueError(name)
        entries[name] = path.read_bytes()
    entries['SHA256SUMS'] = ''.join(
        f'{sha256(entries[k]).hexdigest()}  {k}\n' for k in sorted(entries)).encode()
    return entries


def pack(entries):
    data = BytesIO()
    with ZipFile(data,'w') as z:
        for k in sorted(entries):
            info = ZipInfo(k,(2027,1,1,0,0,0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            z.writestr(info,entries[k],compress_type=ZIP_DEFLATED,compresslevel=9)
    return data.getvalue()


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true',help='check without rewriting')
    options = parser.parse_args()
    entries = items()
    raw = ARCHIVE.read_bytes() if options.check else pack(entries)
    with ZipFile(BytesIO(raw)) as z:
        if sorted(z.namelist()) != sorted(entries):
            raise ValueError('Review ZIP inventory differs')
        for k,v in entries.items():
            if z.read(k) != v:
                raise ValueError('ZIP differs from '+k)
    digest = f'{sha256(raw).hexdigest()}  {ARCHIVE.name}\n'.encode('ascii')
    if options.check:
        if DIGEST.read_bytes()!=digest:
            raise ValueError('Digest differs')
    else:
        ARCHIVE.write_bytes(raw)
        DIGEST.write_bytes(digest)
    print(f'Checked {len(entries)} ZIP entries. SHA-256 {digest.decode().strip()}')


if __name__ == '__main__':
    main()
