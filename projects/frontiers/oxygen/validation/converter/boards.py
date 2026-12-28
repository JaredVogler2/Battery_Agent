"""Read three public board reports. Keep source bytes and plotting nodes outside the repo."""
from bisect import bisect_right
from hashlib import sha256
from itertools import pairwise
from pathlib import Path
from urllib.request import urlopen
import re

REPORTS = {
    "LM5176EVM-HP.pdf": (
        "https://www.ti.com/lit/ug/snvu547/snvu547.pdf",
        "3310ac87778d540ccfed83386b0acc23cbbd8668916785de45a35ca1b9b2c606"),
    "PMP21943.pdf": (
        "https://www.ti.com/lit/ug/tidt133/tidt133.pdf",
        "635959e0ae4eaebc970187fc453f5987ec4f3562e87f3c19ce848d18a7829532"),
    "dc2519a_ug-1355.pdf": (
        "https://www.analog.com/media/en/technical-documentation/user-guides/DC2519A_UG-1355.pdf",
        "13f67f5f19e40c4cb16ae68881a28876a43653533510f7338a1fdd888cf53421"),
}


def reports(directory, fetch=False):
    for name, (url, expected) in REPORTS.items():
        path = Path(directory) / name
        if fetch and not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            with urlopen(url, timeout=60) as response:
                data = response.read()
            if sha256(data).hexdigest() != expected:
                raise ValueError(f"unexpected PDF version for {name}")
            path.write_bytes(data)
        if sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError(f"SHA-256 mismatch for {name}")


def interpolate(points, x):
    """No extrapolation. Assumes increasing abscissae."""
    if not points[0][0] <= x <= points[-1][0]:
        raise ValueError(f"out of range {x}")
    k = min(len(points)-1, bisect_right(points, (x, float('inf'))))
    (a, b), (c, d) = points[k-1:k+1]
    return b + (d-b)*(x-a)/(c-a)


def vertices(paths, frame, curve, count, x0, x1, y0, y1):
    """Plot frame and center-line vertices. Ignore Bezier smoothing between endpoints."""
    box = paths[frame]['rect']
    edges = paths[curve]['items']
    if paths[frame]['items'][0][0] != 're' or len(edges) != count:
        raise ValueError("unexpected PDF path layout, check PyMuPDF version")
    if any(e[0] not in ('l', 'c') for e in edges):
        raise ValueError("unknown drawing primitive")
    points = [(x0+(x1-x0)*(pt.x-box.x0)/box.width,
               y0+(y1-y0)*(box.y1-pt.y)/box.height)
              for pt in [e[1] for e in edges] + [edges[-1][-1]]]
    if any(x1 <= x0 for (x0, _), (x1, _) in pairwise(points)):
        raise ValueError("nonmonotone plot")
    return points


class LM:
    """TI SNVU547 Fig. 2. Nominal 12 V out. Fig. 3 challenges the VIN interpolation."""
    def __init__(self, paths):
        self.eta = []
        self.x_error = 0.
        for k in (20, 21):  # black and red
            pts = vertices(paths, 10, k, 59, 0, 12, .8, 1.)[1:-1]
            self.x_error = max(self.x_error, max(abs(x-j/5) for j, (x, _) in enumerate(pts, 2)))
            if self.x_error > .004:
                raise ValueError("unexpected current grid")
            self.eta.append([eff for _, eff in pts])
        # Fig. 3 does not give a knot at 12.0 V. Include its 12.1 V neighbor
        # to bracket the 12 V endpoint, then use only the shared domain.
        e, w = [], []
        for k, y0, y1, target in ((46, .9, 1., e), (47, 0., 15., w)):
            target.extend((round(v, 1), y) for v, y in vertices(paths, 35, k, 55, 5, 40, y0, y1))
        if [v for v, _ in e] != [v for v, _ in w]:
            raise ValueError("unaligned traces")
        self.check = [(v, eff, loss) for (v, eff), (_, loss) in zip(e,w) if 8 <= v < 12]
        self.check.append((12., interpolate(e, 12.), interpolate(w, 12.)))
        self.delta = [(v, eff-self.node(v, 50)) for v, eff, _ in self.check]
        # Positive intercept of each linear segment guarantees increasing input power.
        for row in self.eta:
            if min(a-j*(b-a) for j, (a, b) in enumerate(pairwise(row), 2)) <= .03:
                raise ValueError("power inversion would not be unique")

    def node(self, v, j):
        if not 8 <= v <= 12 or not 2 <= j <= 59:
            raise ValueError("outside Fig. 2 domain")
        return ((12-v)*self.eta[0][j-2] + (v-8)*self.eta[1][j-2])/4

    def solve(self, v, current, bias=0., shape=False, output=12.):
        """Solve output*i = v*current*eff(v,i) exactly on the active linear piece."""
        if not -.01 <= bias <= .01 or not 8 <= v <= 12 or current <= 0 or output <= 0:
            raise ValueError("outside operating model")
        b = bias + (interpolate(self.delta, v) if shape else 0.)
        def f(j):
            return v*current*(self.node(v, j)+b) - output*j/5
        a, z = 2, 59
        if f(a) < 0 or f(z) > 0:
            raise ValueError("output current outside unclipped chart")
        while z-a > 1:
            k = (a+z)//2
            if f(k) >= 0:
                a = k
            else:
                z = k
        amps = (a+f(a)/(f(a)-f(z)))/5
        return amps, output*amps/(v*current)


class PMP:
    """TI TIDT133 Tables 2–4. Interpolate W lost at fixed input A, using magnitudes."""
    def __init__(self, pages):
        numbers = re.findall(r'(?m)^\s*(\d+\.\d{2,3})\s*$', '\n'.join(pages))
        if len(numbers) != 8*39:
            raise ValueError("missing table rows")
        self.rows = {v: [] for v in (36, 48, 60)}
        for i in range(0, len(numbers), 8):
            row = tuple(map(float, numbers[i:i+8]))
            v, a, u, out, watts, delivered, reported, eta = row
            if max(abs(v*a-watts), abs(u*out-delivered)) > .05:
                raise ValueError("power crosscheck failed")
            self.rows[round(v)].append(row)
        for grid in self.rows.values():
            if len(grid) != 13 or any(a[1] >= b[1] for a, b in pairwise(grid)):
                raise ValueError("invalid Iin grid")

    def branch(self, nominal, current, field="loss"):
        def ordinate(row):
            if field == "loss":
                return row[4]-row[5]  # use powers, including at open load
            if field == "eta":
                return row[5]/row[4]
            if field == "voltage":
                return row[2]
            raise ValueError(field)
        rows = self.rows[nominal]
        if field in ("low", "high"):
            # Optional assumption. Loss stays within its endpoint values in each current bin.
            for a, b in pairwise(rows):
                if a[1] <= current <= b[1]:
                    bound = min if field == "low" else max
                    return bound(a[4]-a[5], b[4]-b[5])
            raise ValueError("unbracketed source current")
        return interpolate([(r[1], ordinate(r)) for r in rows], current)

    def sample(self, v, current, field="loss", omit48=False):
        nodes = (36, 60) if omit48 else (36, 48, 60)
        return interpolate([(n, self.branch(n, current, field)) for n in nodes], v)


class DC:
    """Analog Devices DC2519A UG-1355 Fig. 3, 10 A output only."""
    def __init__(self, paths):
        self.eta = vertices(paths, 39, 49, 46, 12, 132, .96, 1.)
        self.loss = vertices(paths, 39, 50, 46, 12, 132, 0., 20.)

    def balance(self, current):
        """Input voltage(s) matching the reported 10 A output at nominal 480 W plus loss."""
        roots = []
        for (a, loss), (b, loss2) in pairwise(self.loss):
            fa, fb = a*current-480-loss, b*current-480-loss2
            if fa <= 0 < fb or fb <= 0 < fa:
                roots.append(a-fa*(b-a)/(fb-fa))
        return roots


def load(directory, fetch=False):
    reports(directory, fetch)
    import pymupdf
    with pymupdf.open(Path(directory)/"LM5176EVM-HP.pdf") as pdf:
        lm = LM(pdf[5].get_drawings())
    with pymupdf.open(Path(directory)/"PMP21943.pdf") as pdf:
        pmp = PMP([pdf[i].get_text() for i in (2, 3)])
    with pymupdf.open(Path(directory)/"dc2519a_ug-1355.pdf") as pdf:
        dc = DC(pdf[2].get_drawings())
    return lm, pmp, dc
