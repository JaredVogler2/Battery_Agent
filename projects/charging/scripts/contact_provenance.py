"""C79–80. Audit two public presentations of Niu's contact comparison."""
import argparse
import csv
from dataclasses import dataclass
from fractions import Fraction as Q
import hashlib
import io
from math import exp, fsum, inf, log, log10, pi, sqrt
from pathlib import Path

from optical_controls import read_pairs

RESULTS = Path(__file__).resolve().parents[1] / 'results'


@dataclass(frozen=True)
class Plot:
    tag: str
    digest: str
    page: int
    xref: int
    size: tuple
    xlow: float     # 0.01 Hz
    xhigh: float    # 10 Hz
    top: float      # 1
    bottom: float   # 0

    def hz(self, x):
        return 10**(-2+3*(x-self.xlow)/(self.xhigh-self.xlow))

    def xy(self, f, y):
        return (self.xlow+(self.xhigh-self.xlow)*(log10(f)+2)/3,
                self.bottom-y*(self.bottom-self.top))

    def level(self, y):
        return (self.bottom-y)/(self.bottom-self.top)


SI = Plot('S19', '3e7e2d6f43422fc21c422223a7dfa51451eeca46771835ef411a354e5db5a968',
          18, 125, (693, 483), 147., 665.5, 18.5, 393.5)
REPLY = Plot('R15', 'ad2f4cc38e83c0442e23a0d38c0aa10482b0398dde37abf9eb5846e626871090',
             28, 78, (708, 490), 149., 673.5, 19.5, 399.5)
ARMS = ('enhanced', 'weak')


def image(path, plot):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != plot.digest:
        raise ValueError('unexpected PDF hash')
    import pymupdf
    with pymupdf.open(stream=raw, filetype='pdf') as doc:
        if doc[plot.page-1].get_images()[0][0] != plot.xref:
            raise ValueError('unexpected plot location')
        pm = pymupdf.Pixmap(doc, plot.xref)
        if (pm.width, pm.height) != plot.size or pm.n != 4 or not pm.alpha:
            raise ValueError('expected native premultiplied RGBA')
        data = pm.samples
        # The soft mask is a separate PDF object, including nearly transparent
        # pixels with bright colour fringes in the JPEG version of R15.
        mask = doc.xref_stream(doc[plot.page-1].get_images()[0][1])
        if len(mask) != pm.width*pm.height:
            raise ValueError('unexpected mask')
    # B minus R. Adding a white background to premultiplied data cancels out.
    return [[(data[j+2]-data[j])*mask[j//4]/255 for j in range(i, i+4*pm.width, 4)]
            for i in range(0, len(data), 4*pm.width)]


def extract(plot, pixels, points, arm, threshold, exclusion):
    sign = 1 if arm == 'enhanced' else -1
    markers = [plot.xy(*point) for point in points]
    distances = []
    for x, y in markers:
        # Point locations may be obscured by other symbols or a fitted line.
        distances.append(min((max(abs(u-x), abs(v-y))
                              for u in range(round(x)-8, round(x)+9)
                              for v in range(round(y)-8, round(y)+9)
                              if sign*pixels[v][u] >= threshold), default=inf))
    trace = []
    for u in range(round(plot.xlow)-47, round(plot.xy(1., 0)[0])):
        if any(abs(u-x) <= exclusion for x, _ in markers):
            continue
        ink = [v for v in range(int(plot.top)-3, int(plot.bottom)+4)
               if not (u >= 360 and 30 <= v <= 112)  # mask legend
               and sign*pixels[v][u] >= threshold]
        if not ink or ink[-1]-ink[0] > 15:
            raise ValueError(f'check trace at column {u}')
        trace.append((u, ink[0], ink[-1]))
    return trace, distances


def intervals(plot, trace, dx, dy, stroke):
    """Outer frequency and amplitude boxes including assumed axis allowances."""
    for u, lo, hi in trace:
        if not stroke:
            lo = hi = (lo+hi)/2
        yield (plot.hz(u-dx), plot.hz(u+dx), max(0., plot.level(hi+dy)),
               plot.level(lo-dy))


def pole_bounds(boxes, unit=False):
    """Project all displayed bands for A = G/sqrt(1+z f^2) to z = 1/fc^2."""
    lower = [(y*y, (f*y)**2) for f, _, y, _ in boxes]
    upper = [(y*y, (f*y)**2) for _, f, _, y in boxes]
    if unit:
        lower.append((1., 0.))
        upper.append((1., 0.))
    lo, hi = 0., inf
    for b, m in lower:
        for d, n in upper:
            if m > n:
                hi = min(hi, (d-b)/(m-n))
            elif m < n:
                lo = max(lo, (d-b)/(m-n))
            elif b > d:
                return None
    if lo > hi:
        return None
    return lo, hi


def level_bounds(boxes, target):
    """Crossing frequency bounds assuming only a nonincreasing trace."""
    low = max((f for f, _, y, _ in boxes if y > target), default=0.)
    high = min((f for _, f, _, y in boxes if y < target), default=inf)
    if high < low:
        raise ValueError('inconsistent monotone crossing')
    return low, high


def model(f, g, fc):
    return g/sqrt(1+(f/fc)**2)


def errors(points, g, fc):
    residual = [abs(model(f, g, fc)-y) for f, y in points]
    return sqrt(fsum(v*v for v in residual)/len(points)), max(residual)


def estimate(points, unit=False):
    """Unweighted least squares. Eliminate G, bracket all sampled minima."""
    def profile(t):
        fc = exp(t)
        shape = [model(f, 1., fc) for f, _ in points]
        g = 1. if unit else fsum(z*y for z, (_, y) in zip(shape, points))/fsum(
            z*z for z in shape)
        # derivative wrt log fc, ignoring common positive factor
        slope = fsum((g*z-y)*z*(1-z*z) for z, (_, y) in zip(shape, points))
        return slope, g
    grid = [log(10)*i/20 for i in range(-80, 41)]
    candidates = grid[:1]+grid[-1:]
    values = [profile(t)[0] for t in grid]
    for i, (left, right) in enumerate(zip(values, values[1:])):
        if left <= 0 <= right:
            a, b = grid[i:i+2]
            for _ in range(52):
                mid = (a+b)/2
                if profile(mid)[0] < 0:
                    a = mid
                else:
                    b = mid
            candidates.append((a+b)/2)
    return min(((profile(t)[1], exp(t)) for t in candidates),
               key=lambda fit: errors(points, *fit)[0])


def fit_records(name, fits, original):
    output = []
    for unit in (False, True):
        pars = [estimate(data, unit) for data in fits]
        rho = pars[0][1]/pars[1][1]
        fx, fy = pars[0][1], pars[1][1]
        retention20 = common_capacitance(1, fx, fy, 20)/common_capacitance(.01, fx, fy, 20)
        normalizer20 = 20/rho*pars[1][0]/pars[0][0]
        for arm, points, observed, (g, fc) in zip(ARMS, fits, original, pars):
            rms, peak = errors(observed, g, fc)
            output.append(dict(source=name, height='unit' if unit else 'free', arm=arm,
                               plateau=g, fc_Hz=fc, tau_s=1/(2*pi*fc),
                               time_ratio=rho, capacitance_X_over_Y_if_r20=20/rho,
                               normalizer_X_over_Y_if_r20_equal_optics=normalizer20,
                               C1_over_C001_if_r20_common_C=retention20, workbook_rms=rms, workbook_max=peak,
                               fit_sample_max=errors(points, g, fc)[1]))
    return output


def graph_tables(plot, pixels, observed):
    summary, limits, fits = [], [], []
    for label, thresh, guard, dx, dy, stroke in [
            ('central', 90, 6, 1, 1.5, False),
            ('stroke', 90, 6, 1, 1, True),
            ('strict_ink', 130, 8, 1, 1, True),
            ('wide', 55, 9, 2, 2, True)]:
        boxes, centres = [], []
        for arm, raw in zip(ARMS, observed):
            trace, distances = extract(plot, pixels, raw, arm, thresh, guard)
            bands = list(intervals(plot, trace, dx, dy, stroke))
            boxes.append(bands)
            centres.append([(plot.hz(u), plot.level((hi+lo)/2)) for u, lo, hi in trace])
            g, fc = estimate(raw)
            rms, peak = errors(centres[-1], g, fc)
            pixels_per_unit = plot.bottom-plot.top
            misses = sum(model(fl, g, fc) < yl or model(fh, g, fc) > yh
                         for fl, fh, yl, yh in bands)
            summary.append(dict(source=plot.tag, case=label, arm=arm,
                                columns=len(trace), near_ink_2px=sum(d <= 2 for d in distances),
                                near_ink_4px=sum(d <= 4 for d in distances),
                                free_workbook_outside=misses,
                                rms_px=rms*pixels_per_unit, max_px=peak*pixels_per_unit))
        if label == 'central':
            fits.extend(fit_records(plot.tag, centres, observed))
        for unit in (False, True):
            x, y = [pole_bounds(data, unit) for data in boxes]
            low, high = (sqrt(y[0]/x[1]), sqrt(y[1]/x[0])) if x and y else ('empty', 'empty')
            limits.append(dict(source=plot.tag, case=label,
                               measure='pole_unit' if unit else 'pole_free',
                               min_ratio=low, max_ratio=high))
        for level in (.5, 1/sqrt(2)):
            x, y = [level_bounds(data, level) for data in boxes]
            limits.append(dict(source=plot.tag, case=label,
                               measure='cross_half' if level == .5 else 'cross_sqrt_half',
                               min_ratio=x[0]/y[1], max_ratio=x[1]/y[0]))
    return summary, limits, fits


def common_capacitance(f, fx, fy, r):
    """C(f)/C(0) reproducing the two ideal pole magnitudes at any r >= fx/fy."""
    rho = fx/fy
    if not 1 < rho <= r:
        raise ValueError('expected 1 < time ratio <= resistance ratio')
    return 1/sqrt(1+(f/fx)**2*(r*r-rho*rho)/(r*r-1))


def retention(raw, eps):
    """Sharp conditional bounds. Rational checks on decimal workbook values."""
    rows = [tuple(Q(str(z)) for z in row) for row in raw]
    l, h = Q('.01'), Q(1)
    d = (l/h)**2
    maxima = [max(row[i] for row in rows) for i in (1, 2)]

    def inverse(f, v):
        return 1/(f*(v+eps))**2, 1/(f*(v-eps))**2 if v > eps else inf
    boxes = {f: (inverse(f, x/maxima[0]), inverse(f, y/maxima[1]))
             for f, x, y in rows}

    # q=a(p+B). The pairwise constraint from the first frequency to j gives
    # a lower bound on a. Its companion at j then gives an upper bound on B.
    (_, P), (u, _) = boxes[l]
    (S, _), _ = boxes[h]
    a, j = max(((u-v)/(P-p), f) for f, ((p, _), (_, v)) in boxes.items()
               if P > p and u > v)
    (p, _), (_, v) = boxes[j]
    B = v/a-p
    if not 0 < S < P < inf or not B > 0 or not u == a*(P+B):
        raise ArithmeticError('unexpected active pair')
    c20 = B/399
    c50 = (S-4*d*P)/(1-4*d)
    if not 0 < c50 < S:
        raise ArithmeticError('expected a nontrivial converse')
    # Construct witnesses at both endpoints, respecting every frequency and
    # strictly positive finite capacitances. At c>=S approach p_h=c from above.
    for c in (c20, c50):
        for f, ((pl, pu), (ql, qu)) in boxes.items():
            lower, upper = max(pl, ql/a-B), min(pu, qu/a-B)
            if lower > upper or upper <= c:
                raise ArithmeticError(f'no amplitude witness at {f}')
            if f == l and not lower <= P <= upper:
                raise ArithmeticError('unattainable P')
            if f == h and not lower <= max(c,S) <= upper:
                raise ArithmeticError('unattainable S or limiting case')
    return dict(peak_fraction=float(eps), companion_Hz=float(j), slope_floor=float(a),
                B_ceiling=float(B), P=float(P), S=float(S),
                max_C1_over_C001_at_r_ge20=(sqrt(d*(P-c20)/(S-c20)) if c20 < S
                                            else 'unbounded'),
                max_ratio_at_half_retention=sqrt(1+B/c50))


def run(workbook, supplement, review, write=False):
    raw = next(rows for key, rows, _ in read_pairs(workbook) if key == 'S19_enhanced_weak')
    observed = [[(row[0], row[j]) for row in raw] for j in (1, 2)]
    retention_bounds = [retention(raw, Q(i, 1000)) for i in (30, 50, 75, 100)]
    alignment, bounds = [], []
    fits = fit_records('workbook', observed, observed)
    for plot, path in [(SI, supplement), (REPLY, review)]:
        a, b, c = graph_tables(plot, image(path, plot), observed)
        alignment.extend(a)
        bounds.extend(b)
        fits.extend(c)
    for key, data in [('alignment', alignment), ('bounds', bounds), ('fits', fits),
                      ('retention', retention_bounds)]:
        out = io.StringIO()
        writer = csv.DictWriter(out, data[0], lineterminator='\n')
        writer.writeheader()
        for row in data:
            writer.writerow({k: f'{v:.8g}' if isinstance(v, float) else v for k,v in row.items()})
        dest = RESULTS / f'contact_provenance_{key}.csv'
        if write:
            dest.write_bytes(out.getvalue().encode())
        elif dest.read_bytes() != out.getvalue().encode():
            raise ValueError(f'mismatch in {dest}')
        print(f'{dest.name}: {len(data)} rows')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ('workbook', 'supplement', 'review'):
        parser.add_argument(field, type=Path)
    parser.add_argument('--write', action='store_true')
    run(**vars(parser.parse_args()))
