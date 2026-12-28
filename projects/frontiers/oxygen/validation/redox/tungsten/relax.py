"""Fixed-cell CHGNet tests of selected pairs. Optional dependencies in models.md."""
import argparse
import csv
from itertools import product
from math import dist
from pathlib import Path

from crystal import expand, lattice, vector, mod1
from network import WEIGHTS, load, structure
from deck import VAC

# Li numbering in the 2x2x2 cell. Only near/far and plane/other prespecified.
CANDIDATES = dict(VAC, best=(34, 44), pristine=(33, 40), cross=(19, 44),
                  near1=(27,), far1=(31,), best1=(34,), best2=(44,))
GROUPS = {'primary': ('full', 'near', 'far', 'plane', 'other'),
          'explore': ('best', 'pristine', 'cross', 'offset'),
          'single': ('near1', 'far1', 'best1', 'best2')}


def lift(name, size):
    """Lift images nearest Mn1 for near configurations, then translate *both*."""
    if size == 2:
        return CANDIDATES[name]
    if size < 2:
        raise ValueError('cell too small')
    src, shift = {'far': ('near', (1, 0, 0)), 'other': ('plane', (0, 0, 1)),
                  'far1': ('near1', (1, 0, 0))}.get(name, (name, (0, 0, 0)))
    source, output = expand(), expand(size)
    origin = vector(source[0].frac, lattice())
    def point(i):
        start = source[i-1].frac
        images = [tuple(u+t for u,t in zip(start, trans))
                  for trans in product((-1, 0, 1), repeat=3)]
        best = min(images, key=lambda x: dist(vector(x, lattice()), origin))
        target = tuple(mod1((2*x+t)/size) for x,t in zip(best, shift))
        site, = [a for a in output if a.element == 'Li' and dist(a.frac, target) < 1.e-9]
        return site.index
    return tuple(point(i) for i in CANDIDATES[src])


def evaluate(model, name, w, size, out, *, ftol=.03, steps=140):
    import numpy as np
    from ase.calculators.calculator import Calculator
    from ase.optimize import LBFGS
    from pymatgen.io.ase import AseAtomsAdaptor

    class Potential(Calculator):
        implemented_properties = ['energy', 'forces']
        def calculate(self, atoms, properties, system_changes):
            super().calculate(atoms, properties, system_changes)
            crystal = AseAtomsAdaptor.get_structure(atoms)
            result = model.predict_structure(crystal, task='ef')
            self.results = {'energy': float(result['e'])*len(atoms),
                            'forces': np.array(result['f'], dtype=float)}

    vac = lift(name, size)
    atoms = AseAtomsAdaptor.get_atoms(structure(vac,w,size))
    start = atoms.positions.copy()
    numbers = [a.index for a in expand(size) if a.index not in vac]
    atoms.calc = Potential()
    opt = LBFGS(atoms, maxstep=.1, logfile=None)
    with out.with_suffix('.csv').open('w', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['step','eV','fmax_eV_A','drmax_A'])
        for done in opt.irun(fmax=ftol, steps=steps):
            e = atoms.get_potential_energy()
            fmax = np.max(np.linalg.norm(atoms.get_forces(), axis=1))
            dx = np.max(np.linalg.norm(atoms.positions-start, axis=1))
            if not np.all(np.isfinite([e,fmax,dx])):
                raise ValueError('failed',out)
            writer.writerow([opt.nsteps,f'{e:.9f}',f'{fmax:.8f}',f'{dx:.8f}'])
            f.flush()
    with out.with_suffix('.xyz').open('w') as f:
        print(len(atoms),file=f)
        print(f'{out.name} final positions in angstrom, then site number and forces (eV/A)',file=f)
        for atom,i,force in zip(atoms,numbers,atoms.get_forces(),strict=True):
            values = [*atom.position, i, *force]
            print(atom.symbol,*(f'{x:.10f}' if j!=3 else x for j,x in enumerate(values)),file=f)
    print(out.name,opt.nsteps,done,e,fmax,dx,flush=True)


def stem(key,name,w,size):
    prefix = 'mp' if key=='0.3.0' else 'transfer'
    return f'{prefix}-{size}-{"W" if w else "host"}-{name}'


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('dest',type=Path)
    p.add_argument('--size',type=int,default=2)
    p.add_argument('--model',choices=tuple(WEIGHTS))
    p.add_argument('--group',choices=tuple(GROUPS),default='primary')
    p.add_argument('--select',choices=tuple(CANDIDATES),nargs='+')
    p.add_argument('--systems',choices=('W','host','both'),default='both')
    a=p.parse_args()
    a.dest.mkdir(exist_ok=True, parents=True)
    cache={}
    for name in (a.select or GROUPS[a.group]):
        for key in ([a.model] if a.model else WEIGHTS):
            if key not in cache:
                cache[key]=load(key)
            for w in ([True,False] if a.systems=='both' else [a.systems=='W']):
                out=a.dest/stem(key,name,w,a.size)
                if out.with_suffix('.xyz').exists():
                    raise FileExistsError(out)
                evaluate(cache[key],name,w,a.size,out)
