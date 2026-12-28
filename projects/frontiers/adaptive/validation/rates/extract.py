"""Optional F20 replay. Supply the three original PDFs in a local directory."""
import argparse
from hashlib import sha256
from io import BytesIO
from pathlib import Path

from rates import HERE, LAN, YANG, ZHANG, serialize

# PDF file identifiers are local names. The digital object identifiers and
# exact download URLs are in README.md. Xrefs are valid for these bytes only.
SHA = {
    'lan': '518bee4e9bcce102fbc7ce800e7de150bddaee7f6c5925c25cad5da2d17db411',
    'arxiv': 'dd79ca788e9098ea5f6c3471a77c16c2293f4f13eedbf8065716712486a3088f',
    'ccpl': 'b8d5ea162b0256fe7053c646e54d62ca3c45c89faabd3f21c654f3634f26a911',
}


def figure(root, name, xref):
    import numpy as np
    import pymupdf
    from PIL import Image
    stream = (root / (name + '.pdf')).read_bytes()
    if sha256(stream).hexdigest() != SHA[name]:
        raise ValueError('Check PDF version for ' + name)
    with pymupdf.open(stream=stream, filetype='pdf') as doc:
        data = doc.extract_image(xref)['image']
    return np.asarray(Image.open(BytesIO(data)).convert('RGB'))


def centers(frame, rect, hue, opening=0):
    """Zero-based coordinates of component bounding box centers, left to right."""
    import numpy as np
    from scipy.ndimage import binary_opening, find_objects, label
    x, y, right, bottom = rect
    r, g, b = frame[y:bottom, x:right].transpose(2, 0, 1)
    mask = {
        'purple': (r > 120) & (g < 150) & (b > 160),
        'blue': (b > 170) & (r < 130) & (g < 140),
        'green': (g > 155) & (b < 120) & (r < 120),
        'red': (r > 175) & (b < 125) & (g < 125),
    }[hue]
    if opening:
        mask = binary_opening(mask, np.ones((opening, opening)))
    return sorted((x + (h.start + h.stop - 1) / 2, y + (v.start + v.stop - 1) / 2)
                  for v, h in find_objects(label(mask)[0])
                  if h.stop - h.start >= 4 and v.stop - v.start >= 3)


def observations(root):
    import numpy as np
    # Five consecutive markers per nominal rate block, including returns.
    def cycles(panel, pts, blocks, x0, dx):
        if len(pts) != 5 * len(blocks):
            raise ValueError(panel + ' marker count')
        for i, (x, y) in enumerate(pts, 1):
            if abs(x - x0 - i * dx) > 2:
                raise ValueError(panel + ' cycle coordinate')
            block = (i - 1) // 5
            yield dict(panel=panel, group=block + 1, rate_C=blocks[block],
                       cycle=i, x_px=x, y_px=y)

    lan = figure(root, 'lan', 74)
    yield from cycles('L4b', centers(lan, (800, 50, 1350, 219), 'purple'),
                      LAN, 824.5, (1372.5 - 824.5) / 40)
    yang = figure(root, 'arxiv', 86)
    for panel, color in [('Y5b_gel', 'blue'), ('Y5b_base', 'red')]:
        yield from cycles(panel, centers(yang, (780, 100, 1212, 209), color),
                          YANG, 777, (1203 - 777) / 30)
    history = figure(root, 'arxiv', 100)
    pts = sorted(centers(history, (990, 160, 1294, 187), 'blue') +
                 centers(history, (990, 300, 1294, 314), 'blue'))
    yield from cycles('Y6c', pts, ('',) * 5, 984, (1281 - 984) / 25)

    chart = figure(root, 'ccpl', 23)
    for panel, color in [('Z6a_60', 'blue'), ('Z6a_80', 'green')]:
        # Opening suppresses the smooth green line connecting the markers.
        pts = centers(chart, (250, 124, 752, 641), color, 4 if color == 'green' else 0)
        ticks = (282.5, 413.5, 489.5, 585.5, 648.5, 715.5)
        for i, (c, tick, (x, y)) in enumerate(zip(ZHANG, ticks, pts, strict=True), 1):
            if abs(x - tick) > 2:
                raise ValueError(panel + ' logarithmic rate coordinate')
            yield dict(panel=panel, group=i, rate_C=c, cycle='', x_px=x, y_px=y)

    # In each profile read a horizontal slice through the terminal marker.
    # Intervals are [left, right) in original pixel coordinates.
    profiles = figure(root, 'ccpl', 19)
    for i, (rate, left, right) in enumerate([(0.5, 1000, 1050), (1, 904, 947)], 1):
        line = profiles[900, left:right, :]
        xp = np.flatnonzero(line.min(axis=1) < 163) + left
        yield dict(panel='Z5a_80', group=i, rate_C=rate, cycle='',
                   x_px=float(np.median(xp)), y_px=900)

    # The 24 h trace is dashed. Use a visible part just *above* cutoff to
    # bound the delivered charge from below. Never extend it to 2.5 V.
    rec = figure(root, 'lan', 90)
    cut = [('before', 1862, 1873, 467), ('after', 1546, 1567, 467),
           ('2h', 1659, 1679, 467), ('6h', 1736, 1758, 467),
           ('12h', 1841, 1855, 467), ('24h_partial', 1853, 1861, 450)]
    for tag, left, right, y in cut:
        line = rec[y, left:right, :]
        xp = np.flatnonzero(line.min(axis=1) < 163) + left
        if not 2 <= len(xp) <= 6:
            raise ValueError('L5e slice ' + tag)
        yield dict(panel='L5e', group=tag, rate_C=0.5, cycle='',
                   x_px=float(np.median(xp)), y_px=y)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('root', type=Path)
    cli.add_argument('--write', action='store_true')
    args = cli.parse_args()
    data = serialize(observations(args.root))
    dest = HERE / 'readings.csv'
    if args.write:
        dest.write_text(data)
    elif data != dest.read_text():
        raise SystemExit('Image readings differ')
    print('Matched ' + str(len(data.splitlines()) - 1) + ' positions')
