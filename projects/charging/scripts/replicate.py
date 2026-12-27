"""Exact conditional test on the two smaller-replicate archive partitions."""
from itertools import permutations
from collections import Counter
import csv
import numpy as np
from run import load, OUT


def points(s, y, i, j):
    # Higher score predicts shorter life. Two points per win, one per tie.
    return int(1 + np.sign(s[i]-s[j])*np.sign(y[j]-y[i]))


def evaluate(scores, life, labels, source, stratify=False):
    null = Counter({0: 1})
    counts = Counter()
    for g in np.unique(labels):
        mask = labels == g
        s, y, f = scores[mask], life[mask], source[mask]
        pairs = [(i, j) for i in range(len(y)) for j in range(i) if y[i] != y[j]]
        if not pairs:
            continue
        counts['groups'] += 1
        counts['cells'] += len(y)
        for i, j in pairs:
            category = 'within' if f[i] == f[j] else 'across'
            counts[category] += 1
            counts[category+'_points'] += points(s, y, i, j)
        order = np.array(list(permutations(range(len(s)))))
        if stratify:
            order = order[(f[order] == f).all(axis=1)]
        shuffled = s[order]
        a, b = np.array(pairs).T
        signs = np.sign(shuffled[:, a] - shuffled[:, b]) * np.sign(y[b]-y[a])
        dist = Counter((len(pairs) + signs.sum(axis=1)).astype(int).tolist())
        combined = Counter()
        for a, na in null.items():
            for b, nb in dist.items():
                combined[a+b] += na*nb
        null = combined
    observed = counts['within_points'] + counts['across_points']
    p = sum(n for k, n in null.items() if k >= observed)/sum(null.values())
    n = counts['within'] + counts['across']
    return [counts['groups'], counts['cells'], observed/2, n, observed/(2*n),
            counts['within_points']/2, counts['within'],
            counts['across_points']/2, counts['across'], p]


def main():
    a, b, qa, qb, ya, yb = load('replication.sha256')
    assert len(a) == len(qa) == len(ya) and len(b) == len(qb) == len(yb)
    q = np.vstack((qa[:, :21], qb[:, :21]))
    y = np.r_[ya, yb]
    profiles = np.vstack((a, b))
    assert np.isfinite(q[:, 5:]).all() and np.isfinite(y).all()
    assert np.isfinite(profiles).all()
    labels = np.unique(profiles, axis=0, return_inverse=True)[1].ravel()
    source = np.arange(len(y)) >= len(a)
    OUT.mkdir(exist_ok=True)
    with (OUT/'replication.csv').open('w', newline='') as file:
        writer = csv.writer(file, lineterminator='\n')
        writer.writerow('rule,groups,cells,correct,pairs,accuracy,within_correct,within_pairs,across_correct,across_pairs,exact_p,file_stratified_p'.split(','))
        for shift in (0, 1):
            early = q[:, 5+shift:10+shift].mean(1)
            late = q[:, 15+shift:20+shift].mean(1)
            for key, risk in [('change', late-early), ('baseline', -early)]:
                writer.writerow([key+('_shift' if shift else ''),
                                 *evaluate(risk, y, labels, source),
                                 evaluate(risk, y, labels, source, stratify=True)[-1]])


if __name__ == '__main__':
    main()
