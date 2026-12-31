"""Build a portable review subset from an explicit path list. No network."""
from hashlib import sha256
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from reproduce import files, HERE, PROOF, ROOT


INTRO = """Optical amplitudes alone leave single-particle resistance changes ambiguous

Human review draft, 31 December 2026. See the Methods disclosure about
substantial use of OpenAI Codex in the research and writing.

Start with these files
  manuscripts/particle-resistance/article.pdf
  manuscripts/particle-resistance/supplement.pdf
  manuscripts/particle-resistance/REPRODUCE.md
  manuscripts/particle-resistance/literature.md

Extract the entire archive and run from the directory containing this file
  python3 -B manuscripts/particle-resistance/reproduce.py --tests

Python 3.11+ with the standard library is sufficient for the offline checks.
Two source checks skip without the original XLS. The guide explains how
to compare with the public workbook and rebuild the documents and figures.

Optical values are adapted from Niu et al. (2022), Supplementary Fig. 19,
https://doi.org/10.1038/s41467-022-30058-4 under CC BY 4.0
https://creativecommons.org/licenses/by/4.0/
Each state's readings were converted to fractions and divided by its peak.
All phase, impedance and limiting capacitance values here are predictions.

The full project is available at
https://github.com/JaredVogler2/Battery_Agent/tree/main/manuscripts/particle-resistance
"""


def extras():
    yield PROOF/'search.py'
    for name in ('article.pdf', 'supplement.pdf', 'article.tex', 'supplement.tex',
                 'style.tex', 'build.py', 'bundle.py', 'figures.py', 'discover.py', 'literature.md',
                 'figures/figure1.pdf', 'figures/figure2.pdf',
                 'figures/comparison.csv', 'figures/dispersion.csv'):
        yield HERE/name


def build():
    archive = HERE/'review-package.zip'
    items = {'START-HERE.txt': INTRO.encode()}
    for path in [*files(), *extras()]:
        key = path.resolve().relative_to(ROOT).as_posix()
        if key in items:
            raise ValueError(key)
        items[key] = path.read_bytes()
    items['SHA256SUMS'] = ''.join(
        f'{sha256(items[name]).hexdigest()}  {name}\n' for name in sorted(items)
    ).encode()
    with ZipFile(archive, 'w') as z:
        for key, contents in sorted(items.items()):
            info = ZipInfo(key, (2026, 12, 31, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            z.writestr(info, contents, compress_type=ZIP_DEFLATED, compresslevel=9)
    with ZipFile(archive) as z:
        for key, contents in items.items():
            if z.read(key) != contents:
                raise ValueError(key)
    print(f'{len(items)} entries. SHA-256 {sha256(archive.read_bytes()).hexdigest()}')


if __name__ == '__main__':
    build()
