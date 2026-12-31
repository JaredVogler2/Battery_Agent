"""Assemble the review files with stable names and a SHA-256 inventory."""
from hashlib import sha256
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from reproduce import files, HERE, ROOT


INTRO = """Testing a mass-loss explanation for the capacity gain of a washed tungsten-treated cathode

For human review, 31 December 2026. See Methods for the substantial use of
OpenAI Codex in the reasoning, computation, interpretation and writing.

Read these first
  manuscripts/tungsten-balance/article.pdf
  manuscripts/tungsten-balance/supplement.pdf
  manuscripts/tungsten-balance/REPRODUCE.md
  manuscripts/tungsten-balance/source-audit.md
  manuscripts/tungsten-balance/trial.md

Extract everything and run from the folder containing this file
  python3 -B -S manuscripts/tungsten-balance/reproduce.py --tests

Python 3.11+ and the standard library suffice offline. The reproduction
guide explains how to repeat the optional checks against the original PDFs
and XML, build the article and verify the package.

Source measurements from Ying et al., Science Advances 12, eaei9538 (2026),
https://doi.org/10.1126/sciadv.aei9538, Figs. S16 and S17 and Table S2.
Copyright 2026 the authors. CC BY-NC 4.0
https://creativecommons.org/licenses/by-nc/4.0/
We digitized discharges, transcribed elemental ratios and derived mass and
energy bounds. Original publications and figure images are not included.
No new experimental data. Trial examples are synthetic.

https://github.com/JaredVogler2/Battery_Agent/tree/main/manuscripts/tungsten-balance
"""


def extras():
    for name in ('article.pdf supplement.pdf article.tex supplement.tex style.tex '
                 'figures/comparison.pdf figures/tolerance.pdf figures.py build.py '
                 'bundle.py literature.md').split():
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
