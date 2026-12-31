"""Create a deterministic, portable review package from an explicit list."""
from hashlib import sha256
import posixpath
import re
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from reproduce import files, HERE, V, C, PILOT, CLOCK, ROOT

INTRO = """Staggered starts reduce specimen requirements in a model of lithium-sulfur recovery tests

Review draft, 31 December 2026. See Methods for the substantial use of
OpenAI Codex and AI agents in the research, computation and writing.

Read these first
  manuscripts/recovery-scheduling/article.pdf
  manuscripts/recovery-scheduling/supplement.pdf
  manuscripts/recovery-scheduling/REPRODUCE.md
  manuscripts/recovery-scheduling/literature.md

Extract everything and run from the folder containing this file
  python3 -B manuscripts/recovery-scheduling/reproduce.py --tests

The numerical checks work offline using Python 3.11+ with the standard
library. Optional checks against original source files and the tools for
rebuilding the plots, PDFs and archive are described in REPRODUCE.md.

Earlier proof notes in projects/frontiers/adaptive/validation/cohort
include variants with different clocks and observation assumptions.
Use the article and supplement for the assumptions of the main comparison.
The archive links to GitHub for related notes outside the review subset.

Source readings digitized from Zhang, Marinescu, Walus and Offer (2016),
https://doi.org/10.1016/j.electacta.2016.10.032, Figs. 3 and 4.
Timing windows extracted from Knap, Bouzek and Carda (2025), version 1,
https://doi.org/10.5281/zenodo.16527416. © 2025 Dominika Capkova.
Licensed under CC BY 4.0, https://creativecommons.org/licenses/by/4.0/.
We derived times of voltage crossings and differences between durations.
No original PDF or raw voltage file is included. The controller histories
are synthetic. No new battery experiments have been performed.

https://github.com/JaredVogler2/Battery_Agent/tree/main/manuscripts/recovery-scheduling
"""


def extras():
    for directory, names in (
        (HERE, 'article.pdf supplement.pdf article.tex supplement.tex style.tex '
               'build.py bundle.py figures.py literature.md '
               'figures/timeline.pdf figures/timeline.csv '
               'figures/sensitivity.pdf figures/sensitivity.csv'),
        (V, 'endpoint.md variation/theory.md variation/evidence.md physical/sources.md'),
        (C, 'pathcheck/README.md deadlines/README.md'),
        (PILOT, 'horizon.md validation.md gate.py example.csv'),
        (CLOCK.parent, 'necessity.md schedule.md lower/proof.md'),
        (CLOCK, 'README.md proof.md general/README.md'),
    ):
        for name in names.split():
            yield directory / name


def resolve_links(key, contents, paths):
    """Preserve internal links. Route optional background material to GitHub."""
    def link(match):
        dest = match[1]
        ref, sep, anchor = dest.partition('#')
        if not ref or '://' in ref:
            return match[0]
        path = posixpath.normpath(posixpath.join(posixpath.dirname(key), ref))
        if path in paths or path + '/README.md' in paths:
            return match[0]
        if path.startswith('../'):
            raise ValueError(dest)
        view = 'tree' if ref.endswith('/') else 'blob'
        return f'](https://github.com/JaredVogler2/Battery_Agent/{view}/main/{path}{sep}{anchor})'
    return re.sub(r'\]\(([^)]+)\)', link, contents.decode()).encode()


def build():
    archive = HERE/'review-package.zip'
    items = {'START-HERE.txt': INTRO.encode()}
    for path in [*files(), *extras()]:
        key = path.resolve().relative_to(ROOT).as_posix()
        if key in items:
            raise ValueError(key)
        items[key] = path.read_bytes()
    for key in items:
        if key.endswith('.md'):
            items[key] = resolve_links(key, items[key], items)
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
