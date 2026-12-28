"""Optional floating point search for exact certificates. No result relies on the LP.

Run from this directory. Python 3.12, scipy and numpy, one BLAS thread.
"""
import argparse
from fractions import Fraction as Q
import json
from pathlib import Path
import warnings
import numpy as np
import scipy.optimize as so

import envelope as e

warnings.filterwarnings('ignore', message='Unrecognized options.*threads', category=so.OptimizeWarning)
X_REF = Q('.12380924')
Y_REF = Q('.49249556')
OFFSETS = [*range(0, 200, 10), 200, 300, 400, 550, 750, 1500, 3000, 6000, 12000]
NODES = [float(t) for t in e.FREQS]


def labels():
    for j, (arm, k) in enumerate(e.OBS):
        yield f'{j}/lower'
        yield f'{j}/upper'
        x = X_REF if not arm else Y_REF
        for v in sorted({x+s*Q(i, 100000) for s in (-1, 1) for i in OFFSETS}):
            if 0 <= v <= 1:
                yield f'{j}/{v}'
    yield 'mass'
    yield 'ratio'


def features(t):
    n = len(t)
    X = np.zeros((n+3, len(NODES)*2+4))
    for i, f in enumerate(NODES):
        X[:n, 2*i] = f*f/(t*t+f*f)
        X[:n, 2*i+1] = f*t/(t*t+f*f)
    X[:n, -4] = 1.
    X[-3] = X[0]
    X[-3, -3] = 1.
    X[-2:, -2:] = np.eye(2)
    scale = X[:, 0]+.25*X[:, -6]+.001
    scale[-2:] = [.10, .002]
    return X, scale


def refine(z, seed):
    def val(a):
        t = np.exp(a)
        u = z[-4]
        for i, f in enumerate(NODES):
            u = u+f*(z[i*2]*f+z[2*i+1]*t)/(f*f+t*t)
        return u/(1.e-3+.25*100/(100+t*t)+1.e-6/(1.e-6+t*t))
    a = np.linspace(-34, 40, 7201)
    g = val(a)
    ids = np.where((g[1:-1] >= g[:-2]) & (g[1:-1] > g[2:]) & (g[1:-1] > -0.05))[0]+1
    values = []
    for k in ids:
        best = so.minimize_scalar(lambda x: -val(x), bounds=(a[k-1], a[k+1]),
                                  method='bounded', options={'xatol':1e-11})
        values.append(np.exp(best.x))
    return np.unique(np.r_[seed, values])


def choose_branch(X, scale, sol, box):
    # Use the finite grid's competing measure only to choose where to split.
    terms = X.T@(-sol.ineqlin.marginals/scale)
    def value(arm, k):
        f = e.DATA[k][0]
        i = e.FREQS.index(f)
        R = terms[-2] if not arm else e.RATIO*terms[-2]+terms[-1]
        return np.hypot(terms[2*i], terms[2*i+1]+float(f)*R)
    scores = []
    for j, (arm, k) in enumerate(e.OBS):
        ref = value(arm, 1)*float(e.DATA[1][arm+1]-e.E)
        obs = value(arm, k)*float(e.DATA[k][arm+1]+e.E)
        a, b = box[j]
        scores.append(min(max(0., ref-obs), max(obs, .1)*float(b-a)**2*.51))
    if max(scores) < 1e-12:
        scores = [b-a for a, b in box]
    return int(np.argmax(scores))


class Search:
    def __init__(self, d, bound, mode='absolute', max_nodes=4000):
        self.args = Q(d), Q(bound), mode
        self.labels = list(labels())
        self.initial = np.r_[0, np.geomspace(1e-8, 1e8, 126),
                             [.23236249, 277.70623, 256.33159, 183.67313, 5.33e-6, 1e18]]
        self.visits = 0
        self.max_nodes = max_nodes
        self.refinements = 0

    def search(self, box=e.ROOT, level=0):
        self.visits += 1
        if self.visits > self.max_nodes or level > 70:
            raise RuntimeError(('search budget', self.visits, level, box))
        if self.visits%100 == 0:
            print('nodes', self.visits, 'refinements', self.refinements, 'depth', level, flush=True)
        rows = np.array([e.vector(k, box, *self.args) for k in self.labels], dtype=float)
        weights = np.ones(len(rows))
        weights[-2] = 1./float(self.args[1])
        A = rows*weights[:, None]
        seed = self.initial
        for attempt in range(18):
            X, scale = features(seed)
            M = (X/scale[:, None])@A.T
            sol = so.linprog(np.r_[np.zeros(len(rows)), -1.],
                             np.c_[M, np.ones(len(M))], np.zeros(len(M)),
                             np.r_[np.ones(len(rows)), 0.][None,:], [1.],
                             bounds=[(0,None)]*len(rows)+[(None,None)],
                             method='highs-ds',
                             options={'primal_feasibility_tolerance':1e-10,
                                      'dual_feasibility_tolerance':1e-10,'threads':1})
            if not sol.success:
                raise RuntimeError((sol.message, box))
            if -sol.fun < 1e-10:
                break
            coeff = sol.x[:-1]*weights
            prices = {label: format(w,'.15g') for label,w in zip(self.labels, coeff) if w>0}
            try:
                e.leaf(prices, box, *self.args)
                return prices
            except ValueError as error:
                if str(error) != 'rate sign':
                    print(error, -sol.fun, level, flush=True)
                    break
            self.refinements += 1
            trial = refine(coeff@rows, seed)
            if len(trial) == len(seed):
                break
            seed = trial
        axis = choose_branch(X, scale, sol, box)
        return [axis]+[self.search(b, level+1) for b in e.children(box, axis)]

    def save(self, filename):
        tree = self.search()
        stats = e.verify(tree, *self.args)
        record = {'d': str(self.args[0]), 'bound':str(self.args[1]),
                  'mode':self.args[2], 'stats':stats, 'tree':tree}
        print(filename, stats, 'extra LP solves', self.refinements, flush=True)
        filename.write_text(json.dumps(record, separators=(',',':'))+'\n')


if __name__ == '__main__':
    cmd = argparse.ArgumentParser(description=__doc__)
    cmd.add_argument('file', type=Path)
    cmd.add_argument('d')
    cmd.add_argument('bound')
    cmd.add_argument('--mode', choices=('absolute','normalized'), default='absolute')
    args = cmd.parse_args()
    Search(args.d, args.bound, args.mode).save(args.file)
