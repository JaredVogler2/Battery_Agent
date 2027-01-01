"""Cold conductivity splits, solvent comparisons and adverse transfer checks.

Run without arguments to compare all tables with their archived bytes.
Only --write changes generated files. All conductivity is in mS/cm.
"""
import argparse
import csv
from dataclasses import dataclass
from hashlib import sha256
from io import StringIO
from itertools import combinations
from statistics import mean, median, stdev

from extract import HERE, MASS, MOLES, GRID, EXTRA, require

CUT = 1.25
FLAG = 0.52
SALTS = (0, 10, 50, 90, 100)
PC = (0, 7, 35, 63, 70)
HASHES = {
    'curves.csv': 'de09167b8fafdb93bf34ecbf902128b2173ec576e0e4ee8218f164c047edb1ed',
    'published_fits.csv': 'f975ad90f9ebaefa2aa574a77f6014ca22715e35831aa0785dd4c2415927c243',
}


def table(name):
    path = HERE / 'data' / name
    require(sha256(path.read_bytes()).hexdigest() == HASHES[name], f'Unexpected {path}')
    with path.open(newline='') as f:
        return list(csv.DictReader(f))


@dataclass(frozen=True)
class Curve:
    trace: str
    recipe: str
    first: int
    grams: tuple
    mmol: tuple
    k: dict

    @classmethod
    def parse(cls, row):
        return cls(row['trace'], row['recipe'], int(row['first_record']),
                   tuple(float(row[s]) for s in MASS),
                   tuple(float(row[s]) for s in MOLES if row[s]),
                   {t: float(row[f'k{t}']) for t in sorted(GRID + EXTRA) if row[f'k{t}']})

    @property
    def solvent(self):
        return tuple(100*x/sum(self.grams[:3]) for x in self.grams[:3])

    @property
    def salts(self):
        return self.grams[3]*1000/151.904, self.grams[4]*1000/187.060

    @property
    def fsi(self):
        return 100*self.salts[1] / sum(self.salts)

    @property
    def molal(self):
        return sum(self.salts) / sum(self.grams[:3])

    @property
    def reported(self):
        return sum(self.mmol[3:]) / sum(self.grams[:3]) if self.mmol else None

    @property
    def monotone(self):
        y = list(self.k.values())
        return all(a < b for a, b in zip(y, y[1:]))

    @property
    def low(self):
        return self.k[-20] < CUT

    @property
    def flag(self):
        return self.k[0] / self.k[20] < FLAG

    @property
    def normal(self):
        return 0.8 <= self.molal <= 1.2


def groups(data, key=lambda r: r.recipe):
    result = {}
    for c in data:
        result.setdefault(key(c), []).append(c)
    return result


def recipes(data, tol=1, emc=30, pc_grid=PC):
    """One distinct mass vector per nominal solvent / salt combination."""
    arms = {}
    for salt in SALTS:
        for pc in pc_grid:
            target = (100-emc-pc, pc, emc, salt)
            chosen = [c for c in data if c.normal and c.trace.startswith('Y')
                      and max(abs(a-b) for a, b in zip((*c.solvent, c.fsi), target)) <= tol]
            require(len(groups(chosen)) == 1, (target, list(groups(chosen))))
            arms[salt, pc] = chosen
    require(len({v[0].recipe for v in arms.values()}) == len(arms), 'Overlap')
    return arms


def maxgap(values, trim=0):
    """Maximum adjacent ratio after dropping trim observations from either end."""
    y = sorted(values)
    require(len(y) >= 2 + 2*trim and y[0] > 0, 'Gap requires positive data and enough repeats')
    return max((y[i]/y[i-1], i) for i in range(1+trim, len(y)-trim))


def ranked(data, t, trim=1, reference=None):
    """Eligible data have positive k at all temperatures used here."""
    pairs = []
    for rid, traces in groups(data).items():
        if len(traces) < 2 + 2*trim:
            continue
        vals = [c.k[t]/(c.k[reference] if reference is not None else 1) for c in traces]
        g, i = maxgap(vals, trim)
        pairs.append((g, rid, i, len(vals)-i))
    return sorted(pairs, reverse=True)


def gap_tables(y, controls):
    base = [c for c in y if c.normal]
    scores, margins = [], []
    for trim in (0, 1):
        for ref in (None, 40):
            for t in GRID:
                if t == ref:
                    continue
                order = ranked(base, t, trim, ref)
                label = 'raw' if ref is None else 'divided_by_k40'
                for r, (g, rid, n, m) in enumerate(order, 1):
                    scores.append(dict(recipe=rid, temperature_C=t, scale=label, trim=trim,
                                       rank=r, max_ratio=g, left_n=n, right_n=m))
                a = min(g for g, rid, *_ in order if rid in controls)
                b = max(g for g, rid, *_ in order if rid not in controls)
                # Independent bounded errors at each raw reading.
                # One factor per scale for every ratio, then compare two gaps.
                x = (a/b)**(0.5 if ref is None else 0.25)
                margins.append(dict(temperature_C=t, scale=label, trim=trim, eligible=len(order),
                                    controls_min=a, others_max=b,
                                    rank_separator_relative_error=max(0.0, (x-1)/(x+1))))
    return scores, margins


def metrics(traces):
    c = traces[0]
    z = [v.k[-20] for v in traces]
    high = [v for v in z if v >= CUT]
    rows = dict(recipe=c.recipe, EC_wt=c.solvent[0], PC_wt=c.solvent[1], EMC_wt=c.solvent[2],
                FSI_mol_pct=c.fsi, mol_kg=c.molal, n=len(z), n_low=sum(v.low for v in traces),
                min_k=min(z), max_k=max(z), mean_k=mean(z),
                harmonic_k=len(z)/sum(1/v for v in z),
                mean_upper=mean(high) if high else None)
    for t in (-30, -20, -10, 0, 10, 20, 40, 60):
        vals = [v.k[t] for v in traces]
        rows[f'median_{t}'] = median(vals)
        rows[f'cv_{t}'] = stdev(vals)/mean(vals)
    return rows


def split(a, b, salt):
    xa, xb = ([c.k[-20] for c in arm] for arm in (a, b))
    low = [v for v in xa if v < CUT]
    h0, h1 = [mean(v for v in arm if v >= CUT) for arm in (xa, xb)]
    p0, p1 = [mean(v < CUT for v in arm) for arm in (xa, xb)]
    gain = mean(xb)-mean(xa)
    occupancy = (p0-p1)*(h0-mean(low))
    # Most adverse removal of one measurement in each arm for the mean gain.
    delete = mean(sorted(xb)[:-1])-mean(sorted(xa)[1:])
    return dict(FSI_mol_pct=salt, original_low=p0, substituted_low=p1,
                original_mean=mean(xa), substituted_mean=mean(xb), difference=gain,
                original_low_mean=mean(low), original_upper=h0, substituted_upper=h1,
                upper_change=h1-h0, frequency_term=occupancy, residual=gain-occupancy,
                worst_delete_one_difference=delete,
                median_change_20=median(c.k[20] for c in b)/median(c.k[20] for c in a)-1,
                median_change_60=median(c.k[60] for c in b)/median(c.k[60] for c in a)-1)


def summaries(arms):
    stats = [split(arms[s, 0], arms[s, 7], s) for s in SALTS]
    avg = {k: mean(q[k] for q in stats) for k in stats[0] if k != 'FSI_mol_pct'}
    return stats + [dict(FSI_mol_pct='equal_weight', **avg)]


def four_draws(y):
    """Enumerate every four-trace subset to check sensitivity to unequal counts."""
    for recipe, traces in groups([v for v in y if v.normal]).items():
        if len(traces) < 4:
            continue
        gaps = [maxgap([v.k[-20] for v in subset], 1)[0] for subset in combinations(traces, 4)]
        yield dict(recipe=recipe, n=len(traces), subsets=len(gaps), gap_at_least_two=sum(g >= 2 for g in gaps),
                   fraction=sum(g >= 2 for g in gaps)/len(gaps), min_gap=min(gaps), max_gap=max(gaps))


def ledger(data):
    for c in data:
        yield dict(trace=c.trace, recipe=c.recipe, molal_mass=c.molal, molal_reported=c.reported,
                   included=int(c.normal), increases=int(c.monotone), k0_over_k20=c.k[0]/c.k[20],
                   warm_flag=int(c.flag), low_at_minus20=int(c.low))


def challenge_table(y, r):
    for key, cases in [
        ('Y', [c for c in y if c.normal]),
        ('Y_reported_mmol', [c for c in y if .8 <= c.reported <= 1.2]),
        ('Y_below', [c for c in y if c.molal < .8]),
        ('Y_above', [c for c in y if c.molal > 1.2]),
        ('R', [c for c in r if c.normal]),
        ('R_all', r),
    ]:
        for label in ('all', 'monotone'):
            q = [c for c in cases if label == 'all' or c.monotone]
            yield dict(archive=key, subset=label, traces=len(q), recipes=len(groups(q)),
                       flagged_low=sum(c.flag and c.low for c in q),
                       false_alarm=sum(c.flag and not c.low for c in q),
                       missed=sum(not c.flag and c.low for c in q),
                       unflagged_high=sum(not c.flag and not c.low for c in q),
                       max_ec_wt=max(c.solvent[0] for c in q))


def match_fits(y):
    """Match on the authors' features using printed mmol, including both versions of Y016."""
    fits = table('published_fits.csv')
    features = ('x_LiSalt', 'x_LiPF6', 'x_EC', 'x_PC')
    used = set()
    for mmol, curves in groups(y, lambda r: r.mmol).items():
        ec, pc, emc, pf, fs = mmol
        x = ((pf+fs)/sum(mmol), pf/(pf+fs), ec/(ec+emc), pc/(ec+emc+pc))
        matches = [r for r in fits if max(abs(a-float(r[b])) for a, b in zip(x, features)) < 1e-10]
        record = dict(recipe=curves[0].recipe, first_record=curves[0].first,
                      fit_id='', log_mae='', rank='', prediction='', nearest_distance='',
                      low_max='', upper_min='', between_groups='')
        if matches:
            require(len(matches) == 1 and matches[0][''] not in used, x)
            r = matches[0]
            used.add(r[''])
            z = [v.k[-20] for v in curves]
            d = 1000 / 253.15 - 1000 / 333.15
            fit = 1000*x[0]*10**(float(r['S0']) - d*float(r['S1']) - d*d*float(r['S2']))
            mae = float(r['log(MAE arrh fit)'])
            rank = 1 + sum(float(f['log(MAE arrh fit)']) > mae for f in fits)
            record.update(fit_id=r[''], log_mae=mae, rank=rank, prediction=fit,
                          nearest_distance=min(abs(v-fit) for v in z))
            if min(z) < CUT <= max(z):
                left = max(v for v in z if v < CUT)
                right = min(v for v in z if v >= CUT)
                record.update(low_max=left, upper_min=right, between_groups=int(left < fit < right))
        yield record
    require(len(used) == len(fits), 'Some archived fits were not matched')


def load():
    return groups([Curve.parse(r) for r in table('curves.csv')], lambda c: c.trace[0])


def backgrounds(data):
    """Replace one tenth of the original EC at three EMC fractions."""
    matched = set()
    for emc in (30, 50, 70):
        pc = (100-emc)//10
        arms = recipes(data, emc=emc, pc_grid=(0, pc))
        for salt in SALTS:
            a, b = [metrics(arms[salt, pct]) for pct in (0, pc)]
            require(not matched.intersection([a['recipe'], b['recipe']]), 'Overlapping strata')
            matched.update([a['recipe'], b['recipe']])
            row = dict(EMC_wt_pct=emc, PC_new_wt_pct=pc, FSI_mol_pct=salt)
            for name in ('recipe', 'mol_kg', 'n', 'n_low', 'mean_k', 'median_-20', 'median_20',
                         'median_60'):
                row[name+'_original'], row[name+'_new'] = a[name], b[name]
            yield dict(**row, mean_difference=b['mean_k']-a['mean_k'])


def absolute_gaps(data):
    """All loadings, no division, no exclusion by sign or monotonicity."""
    by_recipe = groups(data)
    for t in GRID:
        scores = {}
        for name, group in by_recipe.items():
            v = sorted(c.k[t] for c in group if t in c.k)
            row = dict(temperature_C=t, recipe=name, n=len(v),
                       nonpositive=sum(x <= 0 for x in v), left_n='', left='', right='',
                       gap_mS_cm='', archive_rank='', pooled_rank='')
            if len(v) >= 4:
                gap, i = max((v[i]-v[i-1], i) for i in range(2, len(v)-1))
                row.update(left_n=i, left=v[i-1], right=v[i], gap_mS_cm=gap)
            scores[name] = row
        for name, row in scores.items():
            if row['n'] >= 4:
                ahead = [k for k, r in scores.items() if r['n'] >= 4
                         and r['gap_mS_cm'] > row['gap_mS_cm']]
                row.update(archive_rank=1+sum(k[0] == name[0] for k in ahead),
                           pooled_rank=1+len(ahead))
            yield row


def results():
    all_data = load()
    y, r = all_data['Y'], all_data['R']
    arms = recipes(y)
    controls = {arms[s, 0][0].recipe for s in SALTS}
    scores, margins = gap_tables(y, controls)
    return {
        'classification': list(ledger(y+r)),
        'transfer': list(challenge_table(y, r)),
        'recipes': [metrics(z) for z in groups([v for v in y if v.normal]).values()],
        'allocation': [dict(FSI_target=s, PC_target=p, **metrics(v)) for (s, p), v in arms.items()],
        'contrasts': summaries(arms),
        'gaps': scores,
        'absolute_gaps': list(absolute_gaps(y+r)),
        'backgrounds': list(backgrounds(y)),
        'margins': margins,
        'replicates': list(four_draws(y)),
        'fits': list(match_fits(y))
    }


def encode(rows):
    buf = StringIO()
    w = csv.DictWriter(buf, rows[0].keys(), lineterminator='\n')
    w.writeheader()
    for row in rows:
        w.writerow({k: format(x, '.9g') if isinstance(x, float) else x for k, x in row.items()})
    return buf.getvalue().encode('ascii')


def verify(tables, write=False):
    for name, rows in tables.items():
        file = HERE / 'results' / f'{name}.csv'
        raw = encode(rows)
        if write:
            file.write_bytes(raw)
        require(raw == file.read_bytes(), f'Stale {name}')
        print(f'Checked {len(rows)} rows in {file.name}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    verify(results(), parser.parse_args().write)
