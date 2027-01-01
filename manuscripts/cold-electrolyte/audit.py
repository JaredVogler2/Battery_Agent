"""Reproduce screening and compression diagnostics for archived readings."""
import argparse
import csv
from collections import defaultdict
from dataclasses import astuple
from fractions import Fraction
from functools import lru_cache
from io import StringIO
from itertools import combinations
from math import comb
from pathlib import Path
from statistics import mean, median
import sys

import grouping
from grouping import CUT, PAIRS, require
import screen

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE = ROOT / 'projects/frontiers/cold-electrolyte'
sys.path.insert(0, str(SOURCE))
import study  # noqa: E402

FOCAL = tuple(r for _, a, _, b, _ in PAIRS for r in (a, b))


def encode(rows):
    rows = list(rows)
    out = StringIO()
    writer = csv.DictWriter(out, list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue()


def mixed(vals):
    return bool(vals) and min(vals) < CUT <= max(vals)


@lru_cache(maxsize=4096)
def near(a, b):
    """|log10(a/b)| <= 0.1 for positive rationals, with no logarithm rounding."""
    if min(a, b) <= 0:
        raise ValueError('Positive readings required for the peer check')
    return max(a, b)**10 <= 10*min(a, b)**10


def peer(values):
    """The comparison retains singletons if the original group size is one."""
    if len(values) == 1:
        return values
    return [a for i, a in enumerate(values)
            if any(i != j and near(a, b) for j, b in enumerate(values))]


def subsets(recipe, vals, scope):
    """All unordered draws of each size from this mixed set of archived records."""
    require(mixed(vals) and min(vals) > 0, recipe)
    gap = min(x for x in vals if x >= CUT) / max(x for x in vals if x < CUT)
    for m in range(1, len(vals)+1):
        tally = dict(before_mixed=0, after_mixed=0, after_low_only=0, after_other_only=0,
                     after_empty=0)
        for draw in combinations(vals, m):
            tally['before_mixed'] += int(mixed(draw))
            kept = peer(draw)
            if mixed(kept):
                tally['after_mixed'] += 1
            elif not kept:
                tally['after_empty'] += 1
            elif max(kept) < CUT:
                tally['after_low_only'] += 1
            else:
                tally['after_other_only'] += 1
        n = comb(len(vals), m)
        require(sum(tally.values())-tally['before_mixed'] == n, recipe)
        yield dict(recipe=recipe, domain=scope, n=len(vals), low=sum(x < CUT for x in vals),
                   cross_ratio=screen.number(gap), separated=int(not near(gap, Fraction(1))),
                   draw=m, subsets=n, **tally)


def margins(report):
    """Largest common relative perturbation before a label or peer gap can change."""
    for r in report:
        if r['mixed']:
            left, right = (float(r[k]) for k in ('max_low', 'min_other'))
            ratio = right/left
            limit = (ratio-10**0.1)/(ratio+10**0.1)
            label_limit = min(float(CUT)/left-1, 1-float(CUT)/right)
            yield dict(recipe=r['recipe'], max_low=left, min_other=right, ratio=ratio,
                       log_separation_limit=limit, label_limit=label_limit,
                       joint_limit=min(limit, label_limit))


def readings():
    rows = study.table('curves.csv')
    values = {r['trace']: r['k-20'] for r in rows}
    collections = study.groups([study.Curve.parse(r) for r in rows], lambda c: c.trace[0])
    return collections, values


def compress(data, values):
    for name, group in data.items():
        for rid, records in study.groups(group).items():
            prefix = 'band' if records[0].normal else 'other'
            x = [Fraction(values[c.trace]) for c in records]
            if mixed(x):
                require(name != 'Y' or len({c.mmol for c in records}) == 1, rid)
                yield from subsets(rid, x, name+'_'+prefix)


def audits(primary, values):
    matches = defaultdict(list)
    for entry in study.match_fits(primary):
        if entry['fit_id'] != '':
            matches[entry['recipe']].append(entry)
    population = study.groups([c for c in primary if c.normal])
    scans = []
    for rid, curves in population.items():
        x = [Fraction(values[c.trace]) for c in curves]
        stats = screen.summary(rid, x, CUT)
        fits = matches[rid]
        require(len(fits) == (2 if rid == 'Y016' else 1), rid)
        # In Y016 both fits are above the threshold. Use the smaller prediction
        # and larger error as the more conservative warning scores.
        pred = min(f['prediction'] for f in fits)
        err = max(f['log_mae'] for f in fits)
        require(len({f['prediction'] < CUT for f in fits}) == 1, rid)
        scans.append(dict(recipe=rid, n=stats['n'], low=stats['low'], mixed=stats['mixed'],
                          errors_unavoidable=stats['min_errors'], fit_count=len(fits),
                          predicted=pred, log_error=err, span=float(max(x)/min(x)),
                          mean=mean(x), median=median(x), minimum=min(x),
                          repeated_gap=stats['repeated_gap']))
    for row in scans:
        row['rank_error'] = 1+sum(c['log_error'] > row['log_error'] for c in scans)
        row['rank_low_fit'] = 1+sum(c['predicted'] < row['predicted'] for c in scans)
        row['rank_span'] = 1+sum(c['span'] > row['span'] for c in scans)
    return scans


def display(rows):
    for row in rows:
        yield {k: screen.number(v) if isinstance(v, Fraction)
               else format(v, '.12g') if isinstance(v, float) else v for k, v in row.items()}


def score(rows, flag):
    tagged = [r for r in rows if flag(r)]
    found = sum(r['low'] for r in tagged)
    missed = sum(r['low'] for r in rows)-found
    other = sum(r['n']-r['low'] for r in tagged)
    return dict(recipes=len(tagged), mixed=sum(r['mixed'] for r in tagged),
                lows_in_flagged=found, missed=missed, other_in_flagged=other,
                errors_if_label_all=other+missed)


def methods(rows):
    for name, flag in [
        ('never', lambda r: False),
        ('mean_below', lambda r: r['mean'] < CUT),
        ('archived_fit_below', lambda r: r['predicted'] < CUT),
        ('median_below', lambda r: r['median'] < CUT),
        ('majority_low', lambda r: 2*r['low'] > r['n']),
        ('any_low', lambda r: r['minimum'] < CUT),
        ('repeated_gap_ge_2', lambda r: float(r['repeated_gap'] or 0) >= 2),
        ('six_lowest_fits', lambda r: r['rank_low_fit'] <= 6),
        ('six_largest_errors', lambda r: r['rank_error'] <= 6),
        ('six_largest_spans', lambda r: r['rank_span'] <= 6),
    ]:
        yield dict(rule=name, **score(rows, flag))


def tradeoffs(rows):
    """All assignments of low/other to the six straddling recipes."""
    varied = [r['recipe'] for r in rows if r['mixed']]
    require(len(varied) == 6 and all(r['low'] < r['n'] for r in rows), 'Scope changed')
    choices = []
    for k in range(len(varied)+1):
        for subset in combinations(varied, k):
            choices.append(dict(labelled_low=' '.join(subset),
                                **score(rows, lambda r: r['recipe'] in subset)))
    for c in choices:
        dominated = any(d['missed'] <= c['missed']
                        and d['other_in_flagged'] <= c['other_in_flagged']
                        and d['errors_if_label_all'] < c['errors_if_label_all'] for d in choices)
        yield dict(**c, nondominated=int(not dominated))


@lru_cache(None)
def label_bounds(n, low):
    return grouping.bounds([1]*low+[0]*(n-low))


def thresholds():
    by_recipe = grouping.load()
    x = {k: [r[-20] for r in v] for k, v in by_recipe.items()}
    knots = sorted(set(v for vs in x.values() for v in vs))
    for left, right in zip([None]+knots, knots+[None]):
        low = {k: len(v) if right is None else sum(z < right for z in v)
               for k, v in x.items()}
        b = grouping.equal_weight(label_bounds(na, low[a])-label_bounds(nb, low[c])
                                  for _, a, na, c, nb in PAIRS)
        endpoints = dict(zip(b.__dataclass_fields__, map(grouping.decimal_text, astuple(b))))
        yield dict(left_excluded=screen.number(left, True) if left is not None else '',
                   right_included=screen.number(right, True) if right is not None else '',
                   low_A=sum(low[a] for _, a, _, _, _ in PAIRS),
                   low_B=sum(low[c] for _, _, _, c, _ in PAIRS), **endpoints)


def files():
    data, values = readings()
    focal = encode(dict(recipe=c.recipe, reading_id=c.trace, k_mS_cm=values[c.trace])
                   for c in data['Y'] if c.recipe in FOCAL)
    scans = audits(data['Y'], values)
    screened = screen.report(StringIO(focal), '1.25')
    return {'focal.csv': focal, 'screen.csv': encode(screened),
            'tolerance.csv': encode(display(margins(screened))),
            'ranking.csv': encode(display(scans)), 'rules.csv': encode(methods(scans)),
            'tradeoffs.csv': encode(tradeoffs(scans)), 'thresholds.csv': encode(thresholds()),
            'subsets.csv': encode(compress(data, values))}


def verify(write=False):
    for name, text in files().items():
        path = HERE/name
        if write:
            path.write_bytes(text.encode('ascii'))
        require(path.read_bytes() == text.encode('ascii'), f'Stale {name}')
        print('Checked', name, len(text.splitlines())-1, 'rows')


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--write', action='store_true')
    verify(cli.parse_args().write)
