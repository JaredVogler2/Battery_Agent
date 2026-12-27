"""Offline consistency checks. No fetching, publication or external services."""
import csv
from pathlib import Path
import re
import subprocess
import sys
import xml.etree.ElementTree as ET

root=Path(__file__).resolve().parents[1]
for project in sorted((root/'projects').iterdir()):
    scripts=project/'scripts'
    if scripts.is_dir():
        subprocess.run([sys.executable,'-m','unittest','discover','-s',str(scripts)],check=True,cwd=project)
with (root/'research/claims.csv').open() as file:
    claims=list(csv.DictReader(file))
if len({r['id'] for r in claims})!=len(claims):
    raise ValueError('duplicate claim')
for row in claims:
    path=(root/row['evidence']).resolve()
    if not all(row.values()) or not path.is_relative_to(root) or not path.is_file():
        raise ValueError(row)
for page in root.rglob('*.md'):
    for href in re.findall(r'\]\(([^)]+)\)',page.read_text()):
        target=href.split('#')[0]
        if target and '://' not in target and not (page.parent/target).exists():
            raise ValueError((page,href))
paper=root/'manuscripts/archive-audit'
for script, filename in [('figure.py','overlap.svg'),('errors.py','errors.svg')]:
    svg=paper/filename
    before=svg.read_bytes()
    subprocess.run([sys.executable,str(paper/script)],check=True)
    ET.parse(svg)
    if svg.read_bytes()!=before:
        raise ValueError('updated stale figure, review before release')
print(f"Checked {len(claims)} claim records, relative Markdown paths and both audit figures.")
