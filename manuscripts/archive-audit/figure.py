"""Rebuild the working paper figure using only the standard library."""
import csv
from pathlib import Path
here=Path(__file__).resolve().parent
data=here.parents[1]/'projects/ageing/results'
with (data/'coverage.csv').open() as f:
    totals=list(csv.DictReader(f))[-1]
with (data/'folds.csv').open() as f:
    folds=list(csv.DictReader(f))
assert len({r['cell'] for r in folds})==len({(r['cell'],r['fold']) for r in folds})==33
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="820" height="274" viewBox="0 0 820 274">',
     '<rect width="820" height="274" fill="#f6f8fa"/><g font-family="sans-serif" fill="#172c42">',
     '<text x="24" y="36" font-size="21" font-weight="bold">How often does a test record match training data?</text>']
for i,(name,prob) in enumerate([('Random paths · identical file',float(totals['expected_duplicate_overlap'])),
                               ('Unique files · same cell',float(totals['expected_cell_overlap'])),
                               ('Grouped split · same cell',0)]):
    y=78+54*i
    svg.append(f'<text x="24" y="{y}">{name}</text><rect x="280" y="{y-16}" width="410" height="18" fill="#dbe3e9"/><rect x="280" y="{y-16}" width="{410*prob}" height="18" fill="#006964"/><text x="796" y="{y}" text-anchor="end">{100*prob:.3f}%</text>')
svg.append('<text x="24" y="246" font-size="14">Independent 80% training assignment for random splits. Grouped folds hold out entire cells.</text></g></svg>')
(here/'overlap.svg').write_text('\n'.join(svg)+'\n')
