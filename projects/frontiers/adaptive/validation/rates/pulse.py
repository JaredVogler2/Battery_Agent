"""Lan Fig. S15. Offline threshold audit and optional extraction."""
import argparse
import csv
from hashlib import sha256
import io
from pathlib import Path
from statistics import median
from zipfile import ZipFile

from rates import HERE, Band, corners, serialize


def trace(root):
    import numpy as np
    from PIL import Image
    doc = root / 'ADVS-11-2400953-s001.docx'
    if sha256(doc.read_bytes()).hexdigest() != 'a99dfa17226bf2a56cd05ca109f3771c0f07eb5eff4534dcf5aa68ffb9c993b1':
        raise ValueError('Check supplement version')
    with ZipFile(doc) as archive:
        data = archive.read('word/media/image15.tif')
    if sha256(data).hexdigest() != '8bccfdbf7416ccbdd7fd96e71e9b75d5b20fcc7fe4d17bde7308ab737751e9a3':
        raise ValueError('Check S15 raster')
    rgb = np.asarray(Image.open(io.BytesIO(data)).convert('RGB'))
    r, g, b = rgb.transpose(2, 0, 1)
    curve = (r > 90) & (r < 230) & (g < 100) & (b > 48) & (b > g)
    for x in range(900, 1234):
        yy = np.flatnonzero(curve[190:340, x]) + 190
        if yy.size:
            yield dict(x_px=x, y_px=median(yy.tolist()), shaded=int(125 < g[132, x] < 180))


def stress(a, e):
    return Band(a, a-e, a+e)


def charge(x):
    return corners(lambda p, q, r: (p - q) * 80 / (r - q),
                   x, stress(932, 1.5), stress(1233, 1.5))


def crossing(rows, start, end, sign):
    """First observed crossing in this section, with conservative brackets."""
    target = 346 - (3.10 - 2.4) * (346 - 74) / (4.2 - 2.4)
    f = {x: sign * (rows[x] - target) for x in range(start, end+1)}
    if f[start] >= -3.5 or f[end] <= 3.5:
        raise ValueError('Crossing endpoints unresolved')
    # Point ordinate ±2 px and axis mapping ±1.5 px. A continuous trace between
    # samples can first cross between the last clear point and a possible hit.
    j = next(x for x in f if f[x] >= 0)
    xc = (j - 1) - f[j-1] / (f[j] - f[j-1])
    left = next(x for x in f if f[x] >= -3.5) - 1
    right = next(x for x in f if f[x] >= 3.5)
    return charge(Band(xc, left - 2, right + 2))


def summary():
    with (HERE / 'pulse_positions.csv').open() as f:
        data = list(csv.DictReader(f))
    y = {int(z['x_px']): float(z['y_px']) for z in data}
    band = [int(z['x_px']) for z in data if z['shaded'] == '1']
    if band != list(range(min(band), max(band)+1)):
        raise ValueError('Disjoint shading')
    width = corners(lambda w, span: 80*w/span, stress(len(band), 4), stress(301, 3))
    fixed = corners(lambda w: w * 12, width)
    loose = corners(lambda w, minutes: 60*w/minutes, width, stress(5, 0.5))
    values = dict(
        down_first_mAh_g=crossing(y, 932, 966, 1),
        up_mAh_g=crossing(y, 966, 995, -1),
        down_later_mAh_g=crossing(y, 995, 1200, 1),
        terminal_mAh_g=charge(stress(max(y), 2)),
        shaded_width_mAh_g=width,
        implied_mA_g_5min=fixed,
        implied_mA_g_4p5_to_5p5min=loose,
        implied_pp_h_140ref_5min=corners(lambda i: 100*i/140, fixed),
    )
    for measure, v in values.items():
        yield dict(measure=measure, estimate=v.value, lo=v.lo, hi=v.hi)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--source', type=Path)
    cli.add_argument('--write', action='store_true')
    args = cli.parse_args()

    def output(name, values):
        s = serialize(values)
        if args.write:
            (HERE / name).write_text(s)
        elif (HERE / name).read_text() != s:
            raise SystemExit('Recompute ' + name)
        print('OK', name)

    if args.source:
        output('pulse_positions.csv', trace(args.source))
    output('pulse.csv', summary())
