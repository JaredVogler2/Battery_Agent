"""F07. Read Yuca et al. Fig. 6c and bound the silicon mass with history 101."""
import argparse
import csv
from hashlib import sha256
import io
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCES = {
    'ao5c04052_0006.jpg':'f11b0e695d6dfb6ba924445bd5ea704c6e9d97d1123152c7242721ce6e36835d',
    'ao5c04052_si_001.pdf':'cceae54b3c4523e621607020758c575ecc1591740724165a7e32f42454118965',
    'PMC12332679.1.xml':'16fd4a4f100607a169a375aa069f5f0a4e5266a4f62d2299c63ac3a907706bc2',
}
M = 3579
SILICON = {'SHC10': .70, 'SHC25': .55}
TRIPLES = ((7, 23, 27), (8, 24, 28))
X = {7: 110, 8: 120, 23: 277, 24: 287, 27: 319, 28: 329}


def extract(root):
    from PIL import Image
    import numpy as np
    for name, digest in SOURCES.items():
        if sha256((root / name).read_bytes()).hexdigest() != digest:
            raise ValueError(name)
    im = np.asarray(Image.open(root / 'ao5c04052_0006.jpg').convert('RGB')).astype(int)
    r, g, b = im.transpose(2, 0, 1)
    masks = {
        'PVDF': (np.max(im, axis=2) < 95) & (np.ptp(im, axis=2) < 65),
        'CMC-SBR': (r > 160) & (b < 115) & (g < 100),
        'SHC10': (r < 140) & (g < 160) & (b > 145) & (b-r > 65),
        'SHC25': (r > 155) & (b > 140) & (g < 125),
    }
    for cycle, x in X.items():
        for material, mask in masks.items():
            if cycle in (23, 24) and material not in SILICON:
                continue  # Axis overlap. Do not assign zero to censored controls.
            rows = 350 + np.nonzero(mask[350:486, x-1:x+2])[0]
            yield dict(cycle=cycle, material=material, x=x, n=len(rows),
                       y_min=int(rows.min()), y_median=float(np.median(rows)), y_max=int(rows.max()))


def digitize(rows):
    """Return low, center and high plotted values in mAh/g."""
    def value(y):
        return (488-y) * 5000 / 215
    return {(r['material'], int(r['cycle'])):
            (value(int(r['y_max'])+2), value(float(r['y_median'])), value(int(r['y_min'])-2))
            for r in rows}


def comparisons(data):
    for i, _, j in TRIPLES:
        for m in ('PVDF', 'CMC-SBR', *SILICON):
            lo, a, hi = data[m, i]
            low, c, high = data[m, j]
            yield dict(material=m, before=i, after=j, A=a, C=c, change=c-a,
                       change_low=low-hi, change_high=high-lo, ratio=c/a,
                       ratio_low=low/hi, ratio_high=high/lo)


def analyze(a, b, c, s, K, eta):
    """a, c are low slow readings. b is the high fast reading."""
    if not (0 < s < 1 and K >= 0 and 0 <= eta <= 1 and min(a, b, c) >= 0):
        raise ValueError('invalid charge or model parameters')
    cap = K * (1-s) / s
    if max(a, b, c) > M + cap:
        raise ValueError('infeasible adverse reading')
    xa, xc = [max(0, y-cap)/M for y in (a, c)]
    xb = min(1, b/(eta*M)) if eta else 1
    overlap = max(0, xa+xc-1)
    # eta_star >= 1 or undefined means strict positivity is impossible.
    eta_star = b/(M*overlap) if overlap else None
    # For these data a,c <= M, positivity forces both slow terms above zero.
    k_star = (a+c-M-b/eta)*s/(2*(1-s)) if eta and max(a, c) <= M else None
    return dict(A_min=xa, B_max=xb, C_min=xc, eta_star=eta_star,
                K_star=k_star, fraction_101_min=max(0, overlap-xb))


def scenarios(data):
    for m, s in SILICON.items():
        for i, j, k in TRIPLES:
            a, b, c = data[m, i][0], data[m, j][2], data[m, k][0]
            for K in (0, 500, 1000):
                for eta in (.2, .5, 1.):
                    yield dict(material=m, early=i, fast=j, late=k, A_low=a, B_high=b, C_low=c,
                               s=s, K=K, eta=eta, **analyze(a, b, c, s, K, eta))


def table(rows):
    rows = list(rows)
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator='\n')
    writer.writeheader()
    for row in rows:
        writer.writerow({k: f'{v:.8f}' if isinstance(v, float) else v for k, v in row.items()})
    return out.getvalue()


def run(source=None, write=False):
    def check(name, output):
        path = HERE / name
        if write:
            path.write_text(output)
        elif path.read_text() != output:
            raise ValueError('changed ' + name)

    if source is not None:
        check('pixels.csv', table(extract(source)))
    data = digitize(csv.DictReader((HERE / 'pixels.csv').read_text().splitlines()))
    check('returns.csv', table(comparisons(data)))
    check('thresholds.csv', table(scenarios(data)))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    run(args.source, args.write)
    print('Checked eight C/10 changes and 36 conditional bounds.')
