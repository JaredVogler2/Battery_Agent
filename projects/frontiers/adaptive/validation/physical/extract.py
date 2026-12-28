"""Read just the published markers. Input files and figure audit in sources.md."""
from hashlib import sha256
from pathlib import Path
import os
import re

SOURCES = {
    'knap.pdf': '57b9ca47a32419dd2a6f561f53aa10dd935aaff819c32d2b04e784b1649fb679',
    'zh.pdf': 'f027be6fe45e143a6931b77ba2d9e6be6b6f52807fce4ae337aedd6fcdb8e358',
    'ma.pdf': '1f6659e9c65c16929925c0718d01f9347f087dd81458933a3abda4e8ad5600f5',
}


def read(root, name):
    import pymupdf
    pdf = (Path(root) / name).read_bytes()
    check = pdf
    if name == 'knap.pdf':
        # The repository regenerates its PDF trailer identifier at each
        # download. Normalize only those two strings for the fingerprint.
        check = re.sub(rb'/ID \[<[0-9A-F]{64}> <[0-9A-F]{64}>\]', b'/ID []', pdf)
    if sha256(check).hexdigest() != SOURCES[name]:
        raise ValueError('Expected the manuscript version and checksum in sources.md')
    return pymupdf.open(stream=pdf, filetype='pdf')


def center(shape):
    rect = shape['rect']
    return (rect.x0 + rect.x1) / 2, (rect.y0 + rect.y1) / 2


def zhang(root):
    # Keep model curves distinct from experimental points. Figures 3 and 4
    # have the same bounding box and very different scales.
    doc = read(root, 'zh.pdf')
    f3, f4 = [doc[p - 1].get_drawings() for p in (7, 8)]

    def charge(vec, y):
        zero, top, scale = (35, 49, 3.5) if vec is f3 else (45, 53, 0.4)
        bottom = center(vec[zero])[1]
        return (bottom - y) * scale / (bottom - center(vec[top])[1])

    out = ['figure,arm,first_C,second_C,rest_min,first_Ah,total_Ah,second_marker_Ah,second_by_difference_Ah']
    for arm, indices in [('experiment', (73, 146, 108)), ('simulation', (103, 176, 138))]:
        for n, current in enumerate(('0.2', '0.5', '1')):
            first, total, tri = indices
            first = f3[first + (1 if arm == 'simulation' else 2) * n]
            total = f3[total + (1 if arm == 'simulation' else 2) * n]
            tri = f3[tri + 2 * n]
            assert first['items'][0][0] == 're' and total['items'][0][0] == 'c'
            assert abs(center(first)[0] - center(tri)[0]) < .1
            assert abs(center(total)[0] - center(tri)[0]) < .1
            a, b = [charge(f3, center(d)[1]) for d in (first, total)]
            # Triangular marker is asymmetric, use its centroid rather than box midpoint.
            t = charge(f3, (tri['rect'].y0 + 2 * tri['rect'].y1) / 3)
            assert abs(t - (b - a)) < (.004 if arm == 'experiment' else .008)
            out.append(f'3,{arm},{current},0.2,300,{a:.6f},{b:.6f},{t:.6f},{b-a:.6f}')
    for arm, indices, times in [('experiment', (88, 90, 92, 94, 96), (10, 20, 30, 60, 120)),
                                ('simulation', (106, 108, 110, 112, 114, 116), (5, 10, 20, 30, 60, 120))]:
        x0, x120 = [f4[i]['rect'].x0 for i in (30, 42)]
        for i, m in zip(indices, times, strict=True):
            x, y = center(f4[i])
            assert abs((x - x0) / (x120 - x0) * 120 - m) < .1
            assert f4[i]['items'][0][0] == ('c' if arm == 'experiment' else 're')
            out.append(f'4,{arm},1,1,{m},,,{charge(f4, y):.6f},')
    return '\n'.join(out) + '\n'


def marker_y(drawings, x, color, start, stop, tol):
    # Each marker is ten segments (one path or separate paths). Reject model
    # segments and the legend. x is a nominal plotting location, within 0.3 pt.
    pieces = []
    for d in drawings[start:stop]:
        r = d['rect']
        if d['color'] == color and r.x0 >= x - tol and r.x1 <= x + tol:
            pieces.append(d)
    if not pieces:
        return None
    assert sum(len(d['items']) for d in pieces) == 10
    return (min(d['rect'].y0 for d in pieces) + max(d['rect'].y1 for d in pieces)) / 2


def maurer(root):
    doc = read(root, 'ma.pdf')
    f3, f5 = [doc[p - 1].get_drawings() for p in (4, 6)]
    out = ['figure,DOD_pct,C,rest_min,gain_points,marker_halfheight_points']
    axes = f3[2]['rect']
    # The 0 min reference is shown in this panel. No 80 minute marker.
    for m in range(0, 121, 10):
        y = marker_y(f3, axes.x0 + m * axes.width / 120,
                     f3[50]['color'], 50, len(f3), 2)
        if y is None:
            assert m == 80
            continue
        g = (axes.y1 - y) / axes.height * 12
        out.append(f'3,100,0.8,{m},{g:.5f},{1.51/axes.height*12:.5f}')
    for dod, ia, start, stop, low, span in [(20, 3, 48, 66, -10, 10), (40, 66, 120, 138, 0, 8),
                                            (60, 138, 180, 198, 0, 20), (80, 198, 240, 400, 0, 20)]:
        axes = f5[ia]['rect']
        for current, color in zip(('0.2', '0.4', '0.8'), (48, 54, 60), strict=True):
            for m in (15, 30, 60, 120):
                x = axes.x0 + m * axes.width / 120
                y = marker_y(f5, x, f5[color]['color'], start, stop, 1.6)
                g = low + (axes.y1 - y) / axes.height * span
                out.append(f'5,{dod},{current},{m},{g:.5f},{1.07/axes.height*span:.5f}')
    return '\n'.join(out) + '\n'


def knap(root):
    """Centroids in fixed windows for unambiguous Figure 4 markers."""
    from io import BytesIO
    from PIL import Image
    doc = read(root, 'knap.pdf')
    def raster(n):
        return Image.open(BytesIO(doc.extract_image(n)['image'])).convert('RGB')
    bar, plot = raster(14), raster(19)
    assert bar.size == (975, 589) and plot.size == (975, 579)
    # Fig 3 check on continuous reference and 240-minute between-pulse test.
    tops = [next(y for y in range(589)
                 if abs(bar.getpixel((x, y))[0] - bar.getpixel((x, y))[2]) > 35)
            for x in (168, 255)]
    assert max(abs(y-t) for y, t in zip(tops, (173, 86))) <= 1
    out = ['step_Ah,pause_min,x_px,y_px,percent_of_continuous']
    for step, w, h, mask, marks in [
        ('0.2', 6, 7, lambda r,g,b: b > r+35 and b > g+20,
         [(5,444), (10,409), (30,317), (60,281), (120,207), (240,160)]),
        ('0.1', 8, 10, lambda r,g,b: r > g+60 and r > b+50 and g-b < 100,
         [(5,379), (10,310), (60,180), (240,160)]),
        ('0.05', 9, 13, lambda r,g,b: r > b+80 and g > b+80 and r-g < 95,
         [(5,305), (10,235), (60,131), (240,127)])]:
        for m, y in marks:
            x = round(77 + 880*m/240)
            yy = [j for j in range(y-h-1, y+h+2) for i in range(x-w, x+w+1)
                  if mask(*plot.getpixel((i, j)))]
            assert len(yy) >= 35 and abs(sum(yy)/len(yy)-y) < 2
            yc = round(sum(yy)/len(yy))
            out.append(f'{step},{m},{x},{yc},{100+(508-yc)*35/495:.4f}')
    return '\n'.join(out) + '\n'


if __name__ == '__main__':
    for fn in (zhang, maurer, knap):
        Path(__file__).with_name(fn.__name__ + '.csv').write_text(fn(os.environ['F20_PHYSICAL_SOURCE']))
