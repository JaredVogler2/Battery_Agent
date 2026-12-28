"""Optional CPU replay of all single/pair removals with two CHGNet weights."""
import argparse
import csv
from hashlib import sha256
from itertools import combinations
from math import isfinite
from pathlib import Path

from crystal import expand, lattice, check_cif

HERE = Path(__file__).resolve().parent
WEIGHTS = {
    '0.3.0': 'd14ab7c0f093efe64b60a7bcd540bca10e74fb7f46c86108a079af60524659d1',
    'r2scan': '8eba3db0f35a2788bb3ae22885ad340591e27996f213c6643af522a633b50dad',
}
FILES = {'0.3.0': 'mp.csv', 'r2scan': 'transfer.csv'}
LI = tuple(a.index for a in expand() if a.element == 'Li')


def load(name):
    import chgnet
    from chgnet.model.model import CHGNet
    import torch
    torch.set_num_threads(1)
    torch.manual_seed(17)
    check_cif(HERE/'1514066.cif')
    checkpoint, = (Path(chgnet.__file__).parent/'pretrained'/name).glob('*.tar')
    if sha256(checkpoint.read_bytes()).hexdigest() != WEIGHTS[name]:
        raise ValueError('different pretrained model')
    return CHGNet.load(model_name=name, use_device='cpu').eval()


def structure(vac, w, size=2):
    from pymatgen.core import Structure
    atoms = [a for a in expand(size) if a.index not in vac]
    if len(atoms) != 12*size**3 - len(vac) or atoms[0].index != 1:
        raise ValueError('unexpected count or dopant site')
    elements = ['W' if w and a.index == 1 else a.element for a in atoms]
    return Structure(lattice(size), elements, [a.frac for a in atoms])


def all_sites():
    for n in range(3):
        yield from combinations(LI, n)


def screen(model):
    import torch
    with torch.no_grad():
        for vac in all_sites():
            values = []
            for w in (False, True):
                s = structure(vac, w)
                e = float(model.predict_structure(s, task='e')['e'])*len(s)
                if not isfinite(e):
                    raise ValueError(vac)
                values.append(format(e, '.8f'))
            yield list(vac) + [0]*(2-len(vac)) + values


def run(name, output=None):
    model = load(name)
    path = output/FILES[name] if output else HERE/FILES[name]
    header = ['Li_1', 'Li_2', 'host_eV', 'W_eV']
    if output:
        with path.open('w', newline='') as f:
            writer = csv.writer(f, lineterminator='\n')
            writer.writerow(header)
            for i, row in enumerate(screen(model)):
                writer.writerow(row)
                if i%50 == 0:
                    f.flush()
                    print(name, i, row, flush=True)
        return
    with path.open() as f:
        rows = list(csv.reader(f))
    if rows[0] != header or len(rows) != 530:
        raise ValueError('wrong table')
    worst = 0.
    for calc, target in zip(screen(model), rows[1:], strict=True):
        if calc[:2] != list(map(int, target[:2])):
            raise ValueError('wrong geometry')
        for a, b in zip(calc[2:], target[2:], strict=True):
            err = abs(float(a)-float(b))
            if not err <= 0.002:
                raise ValueError((calc, target))
            worst = max(worst, err)
    print(name, 'max numerical replay difference (eV)', worst)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--model', choices=tuple(WEIGHTS))
    p.add_argument('--write', type=Path, help='save calculations in this directory')
    args = p.parse_args()
    for key in ([args.model] if args.model else WEIGHTS):
        run(key, args.write)
