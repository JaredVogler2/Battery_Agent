"""Sharp correspondence checks for incomplete trace metadata. See pairing.md."""
from itertools import combinations
from math import log10, prod
from statistics import mean, pstdev

from study import CUT, FLAG, GRID, SALTS, groups, load, recipes, require, maxgap


def subsets(n, size):
    return (frozenset(a) for a in combinations(range(n), size))


def compatible(a, b, left, right):
    """Can values on both sides of the split be paired in nondecreasing order?"""
    for flag in (False, True):
        u = sorted(x for i, x in enumerate(a) if (i in left) == flag)
        v = sorted(x for i, x in enumerate(b) if (i in right) == flag)
        if len(u) != len(v) or any(x > y for x, y in zip(u, v)):
            return False
    return True


def propagate(left, a, b):
    """All possible successor labels under a nondecreasing matching."""
    m = len(left[0])
    return [new for new in subsets(len(b), m) if any(compatible(a, b, old, new) for old in left)]


def flag_sets(zero, warm):
    """All possible 0 °C indices flagged under some one-to-one 20 °C pairing."""
    warm = sorted(warm)
    n = len(zero)
    for m in range(n + 1):
        for ids in subsets(n, m):
            # Give large denominators to flags. Sorting within each group
            # is necessary and sufficient for threshold feasibility.
            order = sorted(range(n), key=lambda i: (i in ids, zero[i]))
            if all((zero[i]/x < FLAG) == (i in ids) for i, x in zip(order, warm)):
                yield ids


def choices(z, rising):
    """All (true positives, false positives, errors) compatible with margins."""
    cols = {t: [v.k[t] for v in z] for t in (-20, -10, 0, 10, 20)}
    n = len(z)
    lows = frozenset(i for i, v in enumerate(z) if v.low)
    if rising:
        require(all(all(u <= v for u, v in zip(sorted(cols[t]), sorted(cols[t+10])))
                    for t in (-20, -10, 0, 10)), 'No nondecreasing path arrangement')
    # If flags are impossible the pairing cannot change the counts.
    if min(cols[0])/max(cols[20]) >= FLAG:
        return {(0, 0, len(lows))}
    if rising:
        # Then the 10-degree column adds no restriction on the 0-to-20 map.
        require(max(cols[10]) <= min(cols[20]), '10-to-20 bridge requires a more general solver')
        mid = propagate([lows], cols[-20], cols[-10])
        labels = propagate(mid, cols[-10], cols[0])
    else:
        labels = list(subsets(n, len(lows)))
    return {(len(l & f), len(f - l), len(f ^ l))
            for f in flag_sets(cols[0], cols[20]) for l in labels}


def pairing_bounds(base):
    for policy in ('as_stored', 'any_permutation', 'nondecreasing_minus20_to_20'):
        totals = dict(recipes=0, n=0, low=0)
        for rid, z in groups(base).items():
            if policy == 'as_stored':
                options = {(sum(v.low and v.flag for v in z),
                            sum(not v.low and v.flag for v in z),
                            sum(v.low != v.flag for v in z))}
            else:
                options = choices(z, policy.startswith('nondecreasing'))
            numbers = dict(recipes=1, n=len(z), low=sum(v.low for v in z))
            for i, name in enumerate(('TP', 'FP', 'errors')):
                numbers[name+'_min'] = min(opt[i] for opt in options)
                numbers[name+'_max'] = max(opt[i] for opt in options)
            yield dict(policy=policy, recipe=rid, **numbers)
            for key, number in numbers.items():
                totals[key] = totals.get(key, 0) + number
        yield dict(policy=policy, recipe='all', **totals)


def inversion_counts(columns):
    """Count sequences that fall at least once among all independent draws."""
    ways = [1]*len(columns[0])
    for a, b in zip(columns, columns[1:]):
        ways = [sum(count for count, x in zip(ways, a) if x <= y) for y in b]
    total = prod(len(c) for c in columns)
    return total - sum(ways), total


def projection(target):
    """Weights for a quadratic least squares fit versus 1000/T, evaluated at target."""
    d = [1000/(t+273.15)-1000/333.15 for t in GRID]
    # Modified Gram-Schmidt to get the three columns of Q.
    basis = []
    for j in range(3):
        q = [x**j for x in d]
        for u in basis:
            dot = sum(a*b for a, b in zip(q, u))
            q = [a-dot*b for a, b in zip(q, u)]
        norm = sum(a*a for a in q)**.5
        basis.append([a/norm for a in q])
    i = GRID.index(target)
    return [sum(v[i]*v[j] for v in basis) for j in range(len(GRID))]


def resampling(base):
    w = projection(-20)
    for rid, z in groups(base).items():
        cols = [[v.k[t] for v in z] for t in GRID]
        inverted, total = inversion_counts(cols)
        # Population SD under two finite resampling laws, without Monte Carlo.
        logs = [[log10(x) for x in c] for c in cols]
        independent = sum((a*pstdev(xs))**2 for a, xs in zip(w, logs))**.5
        matched = [sum(a*x for a, x in zip(w, row)) for row in zip(*logs)]
        require(abs(mean(matched)-sum(a*mean(xs) for a, xs in zip(w, logs))) < 1e-12,
                'Expected fitted log conductivity changed')
        yield dict(recipe=rid, n=len(z), stored_with_decrease=sum(
            any(a > b for a, b in zip(row, row[1:])) for row in zip(*cols)),
                   recombined_with_decrease=inverted, recombinations=total,
                   fraction_with_decrease=inverted/total, mean_fit_log10_k=mean(matched),
                   sd_log10_block=pstdev(matched), sd_log10_recombined=independent,
                   spread_ratio=pstdev(matched)/independent)


def persistence(arms):
    """Compare fixed screening cuts with the gaps at two adjacent temperatures."""
    for s in SALTS:
        z = arms[s, 0]
        a = [v.k[-20] for v in z]
        b = [v.k[-10] for v in z]
        n = len(z)
        l = sum(x < CUT for x in a)
        m = sum(x < 2.2 for x in b)
        x, y = sorted(a)[l], sorted(b)[m-1]
        require(x > y and l == m, 'Forced correspondence premise failed')
        require(all(u <= v for u, v in zip(sorted(a), sorted(b))), 'No matching')
        yield dict(recipe=z[0].recipe, FSI_mol_pct=s, n=n, low_minus20=l, low_minus10=m,
                   jointly_low_min=max(0, l+m-n), jointly_low_max=min(l, m),
                   jointly_low_rising=l, min_upper_minus20=x, max_lower_minus10=y,
                   inversion_tolerance=(x-y)/(x+y))


def normalization_bounds(base, controls):
    """Allow *every* linkage to the 40 C denominator, then bounded meter errors."""
    by_recipe = groups(base)
    for t in (-30, -20, -10):
        limits = {}
        for rid, z in by_recipe.items():
            if len(z) < 4:
                continue
            gap, _ = maxgap([c.k[t] for c in z], 1)
            reference = [c.k[40] for c in z]
            stretch = max(reference)/min(reference)
            limits[rid] = (gap/stretch, gap*stretch)
        a = min(b[0] for k, b in limits.items() if k in controls)
        b = max(b[1] for k, b in limits.items() if k not in controls)
        ratio = (a/b)**.25
        yield dict(temperature_C=t, control_lower=a, other_upper=b,
                   guaranteed_error_limit=max(0, (ratio-1)/(ratio+1)))


def results():
    y = load()['Y']
    base = [c for c in y if c.normal]
    arms = recipes(y)
    controls = {arms[s, 0][0].recipe for s in SALTS}
    return dict(pairings=list(pairing_bounds(base)), resampling=list(resampling(base)),
                persistence=list(persistence(arms)),
                normalization=list(normalization_bounds(base, controls)))
