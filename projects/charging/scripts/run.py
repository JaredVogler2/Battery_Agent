"""Run from the project folder with Python 3 and NumPy."""
from pathlib import Path
import hashlib
import io
import urllib.request
import numpy as np

BASE = 'https://raw.githubusercontent.com/petermattia/battery-parameter-spaces/ec9508f9d2d6098f6e9a46dfaf79a222e65d7491/'
OUT = Path('results')


def load(manifest='inputs.sha256'):
    for line in Path(manifest).read_text().splitlines():
        digest, name = line.split()
        data = urllib.request.urlopen(BASE + name, timeout=60).read()
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(name)
        yield np.loadtxt(io.StringIO(data.decode('utf-8-sig')),
                         delimiter=None if 'Qn_test2' in name else ',',
                         skiprows=int('final_results' in name))


def crossing(row, limit, n):
    # Ignore right padding and report onset, not the confirmation cycle.
    low = (row > 0) & (row < limit)
    idx = np.flatnonzero(np.convolve(low.astype(int), np.ones(n), 'valid') == n)
    if not idx.size:
        raise ValueError('censored')
    return idx[0] + 1


def screen(q, life, labels, name):
    delta = q[:, 15:20].mean(1) - q[:, 5:10].mean(1)
    assert np.isfinite(delta).all() and len(delta) == len(labels) == len(life)
    rng = np.random.default_rng(281)
    totals = np.zeros(50001)
    pairs = 0
    stats = []
    for label in np.unique(labels):
        mask = labels == label
        y, d = life[mask], delta[mask]
        if len(y) < 2:
            continue
        a, b = np.triu_indices(len(y), 1)
        # Shuffle scores to keep life ties fixed.
        scores = np.tile(d, (len(totals), 1))
        rng.permuted(scores[1:], axis=1, out=scores[1:])
        direction = np.sign(y[b] - y[a])
        n = np.count_nonzero(direction)
        wins = (n + (np.sign(scores[:, a] - scores[:, b]) * direction).sum(1))/2
        totals += wins
        pairs += n
        stats.append((label, len(y), wins[0], n, 1000*np.ptp(d)))
    np.savetxt(OUT / (name+'.csv'), stats, delimiter=',', fmt='%g',
               header='group_index,cells,correct,pairs,delta_span_mAh', comments='')
    print(name, totals[0], pairs, totals[0]/pairs, np.mean(totals >= totals[0]))


def main():
    OUT.mkdir(exist_ok=True)
    final, q, profiles, other, y = load()
    life = final[:, 3:].ravel()
    np.testing.assert_equal((q > 0).sum(1), life + 10)
    rows = []
    for limit in (.99, .935, .88):
        for n in (1, 2, 3, 5):
            t = np.array([crossing(r, limit, n) for r in q])
            if limit == .88:
                print(n, 'differences', (t-life)[t != life])
                if n > 1:
                    np.testing.assert_equal(t, life)
            ah = np.array([sum(r[:i-1]) for r, i in zip(q, t)])
            for k, p in enumerate(final[:, :3]):
                c4 = .2/(1/6 - sum(.2/p))
                loss = (sum(p)+c4)/(4*4.8)
                group = t.reshape(9, 5)[k]
                rows.append((k, *p, c4, loss, limit, n, group.mean(),
                             np.median(group), group.min(), ah.reshape(9,5)[k].mean()))
    np.savetxt(OUT/'protocols.csv', rows, fmt='%.7g', delimiter=',', comments='',
               header='group_index,C1,C2,C3,C4,relative_I2t,limit_Ah,run,mean_cycles,median_cycles,min_cycles,mean_prior_Ah')
    screen(q, life, np.repeat(np.arange(9), 5), 'exploration')
    screen(other, y, np.unique(profiles, axis=0, return_inverse=True)[1].ravel(), 'transfer')


if __name__ == '__main__':
    main()
