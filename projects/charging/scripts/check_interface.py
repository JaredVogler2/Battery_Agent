"""Independent time-discretized comparison for C31. Only scalar metrics are retained."""
import argparse
import csv
from pathlib import Path

import numpy as np
from scipy.linalg import toeplitz
from scipy.optimize import brentq, linprog

RESULTS = Path(__file__).resolve().parents[1] / 'results'
THETA = .1
ROOTS = np.array([brentq(lambda x: np.sin(x) - x*np.cos(x),
                         n*np.pi, (n+.5)*np.pi) for n in range(1, 321)])
CASES = {
    "spread_0.75": ([.5, .5], [.25, 1.75]),
    "minority": ([.01, .99], [.25, .9975/.99]),
}


def response(name, kappa, n):
    """Impose the shared potential at right endpoints only."""
    weights, radii = (np.array(x) for x in CASES[name])
    if not np.allclose([weights.sum(), weights @ radii], 1):
        raise ValueError("loading")
    t = np.arange(1, n+1)/n
    a = ROOTS**2
    modes = []
    for r in radii:
        u = THETA*t/r**2
        if u[0]*a[-1] < 50:
            raise ValueError("increase modes")
        S = 3*u + .2 - 2*(np.exp(-np.outer(u, a)) @ (1/a))
        modes.append(np.diff(r*S/(3*THETA), prepend=0))
    g = np.array(modes)
    local = np.zeros_like(g)
    concentration = np.zeros_like(g)
    inverse = 1/(g[:, 0]+kappa)
    for j in range(n):
        past = (g[:, 1:j+1]*local[:, :j][:, ::-1]).sum(axis=1)
        potential = (float(j == 0) + weights @ (past*inverse)) / (weights @ inverse)
        local[:, j] = (potential-past)*inverse
        concentration[:, j] = g[:, 0]*local[:, j]+past
        if np.max(np.abs(concentration[:, j]+kappa*local[:, j]-potential)) > 1e-9:
            raise ValueError("linear interface closure")
    if not np.allclose(weights @ local, np.eye(1, n)[0], atol=1e-9, rtol=0):
        raise ValueError("flux closure")
    return concentration


def optimize(name, kappa, n):
    kernels = response(name, kappa, n)
    H = np.vstack([toeplitz(row, np.r_[row[0], np.zeros(n-1)]) for row in kernels])
    if H.min() < -1e-10:
        raise ValueError("negative response")
    # For unit cap maximize normalized charge. Homogeneity gives the peak
    # at unit charge. Dual multipliers give an independent discrete check.
    result = linprog(-np.ones(n)/n, A_ub=H, b_ub=np.ones(2*n), method='highs')
    if not result.success:
        raise ValueError(result.message)
    dual = -result.ineqlin.marginals
    if (np.max(H @ result.x) > 1+1e-7 or np.min(result.x) < -1e-8 or
            np.min(H.T @ dual) < 1/n-1e-7 or dual.min() < -1e-8 or
            abs(dual.sum()+result.fun) > 1e-7):
        raise ValueError("primal or dual residual")
    return -1/result.fun, (H @ np.ones(n)).max()


def figure():
    def select(file, **filters):
        with (RESULTS / file).open() as f:
            row, = [r for r in csv.DictReader(f) if all(r[k] == v for k, v in filters.items())]
        return row

    pairs = []
    for key, label in [('mono', 'Single radius'), ('spread_0.75', 'Two radii')]:
        a = select('population.csv', name=key, theta='1')
        b = select('population_cc.csv', name=key, theta='1')
        pairs.append((label, float(a['floor']), float(b['surface'])))
    for d, label in [('0.5', 'Slower first'), ('1.5', 'Faster first')]:
        a = select('diffusivity.csv', theta='0.3', d_first=d)
        pairs.append((label, (float(a['lower'])+float(a['upper']))/2, float(a['CC'])))
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 453" width="960" height="453" role="img" aria-labelledby="title desc">',
        '<title id="title">When a larger percentage reduction leaves a higher peak</title>',
        '<desc id="desc">The constant-current reference rises more than the best peak in both comparisons.</desc>',
        '<rect width="960" height="453" fill="white"/>',
        '<g font-family="DejaVu Sans, sans-serif" fill="#173249" font-size="15">',
        '<text font-weight="bold" font-size="22" x="28" y="35">A larger percentage reduction can leave a higher peak</text>',
        '<circle cx="36" cy="68" r="6" fill="#006b68"/>',
        '<text x="54" y="73">Lowest possible peak or limiting value</text>',
        '<rect x="422" y="62" width="12" height="12" fill="#af481e"/>',
        '<text x="446" y="73">Constant current</text>',
        '<text x="833" y="73">Reduction</text>',
        '<rect x="20" y="91" width="920" height="31" fill="#edf3f6"/>',
        '<text x="30" y="112" font-weight="bold">Particle sizes at DT/a² = 1   ·   no current ceiling</text>',
        '<rect x="20" y="238" width="920" height="31" fill="#edf3f6"/>',
        '<text x="30" y="259" font-weight="bold">Diffusivity order at mean DT/a² = 0.3   ·   current ceiling twice the mean</text>',
    ]
    def x(v):
        return 221 + 1320*(v-1)
    for y, (label, value, ref) in zip([153, 201, 300, 348], pairs):
        a, b = x(value), x(ref)
        svg.extend([
            f'<text x="30" y="{y+5}">{label}</text>',
            f'<path d="M{a:.2f} {y}H{b:.2f}" stroke="#9bafb9" stroke-width="3"/>',
            f'<circle cx="{a:.2f}" cy="{y}" r="6" fill="#006b68"/>',
            f'<text text-anchor="end" x="{a-12:.2f}" y="{y+5}">{value:.4f}</text>',
            f'<rect x="{b-6:.2f}" y="{y-6}" width="12" height="12" fill="#af481e"/>',
            f'<text x="{b+12:.2f}" y="{y+5}">{ref:.4f}</text>',
            f'<text text-anchor="end" x="925" y="{y+5}" font-weight="bold">{100*(1-value/ref):.1f}%</text>',
        ])
    svg.append('<path d="M221 380H815" stroke="#637785"/>')
    for i in range(5):
        svg.append(f'<text text-anchor="middle" x="{221+132*i}" y="402">{1+i/10:.1f}</text>')
    svg.extend(['<text text-anchor="middle" x="510" y="432">Surface rise divided by final mean rise</text>',
                '</g>', '</svg>'])
    return '\n'.join(svg)+'\n'


def main(write):
    with (RESULTS / 'population_kinetics.csv').open() as f:
        refs = {(x['name'], float(x['kappa'])): x for x in csv.DictReader(f)
                if float(x['theta']) == THETA}
    rows = []
    for name in CASES:
        for kappa in (0, 1, 10, 100):
            ref = refs[name, kappa]
            floor, cc = (float(ref[k]) for k in ['lower', 'cc_peak'])
            last = None
            for n in [64, 128, 256, 512]:
                value, constant = optimize(name, kappa, n)
                if value > constant + 1e-7 or value < floor - .001:
                    raise ValueError((name, kappa, n, value, floor))
                if n == 512 and abs(constant-cc) > .002:
                    raise ValueError("different constant-current estimates")
                rows.append([name, kappa, n, value, constant, value-floor,
                             abs(value-last) if last is not None else 0.0])
                last = value
    out = RESULTS / 'interface_grid.csv'
    header = ['name', 'kappa', 'steps', 'grid_peak', 'grid_cc', 'above_floor', 'change']
    if write:
        with out.open('w', newline='') as f:
            writer = csv.writer(f, lineterminator='\n')
            writer.writerow(header)
            for row in rows:
                writer.writerow(row[:3] + [f'{x:.8f}' for x in row[3:]])
    with out.open() as f:
        keys, *saved = csv.reader(f)
    if keys != header or len(saved) != len(rows):
        raise ValueError("output dimensions")
    for want, got in zip(rows, saved):
        if (got[:3] != list(map(str, want[:3])) or
                not np.allclose(want[3:], list(map(float, got[3:])), atol=1e-7, rtol=0)):
            raise ValueError("stale grid check")
    plot = RESULTS / "peak_comparisons.svg"
    if write:
        plot.write_text(figure())
    if plot.read_text() != figure():
        raise ValueError("stale comparison figure")
    print(f"Verified {len(rows)} discrete linear programs and dual residuals.")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    main(parser.parse_args().write)
