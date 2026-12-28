"""Optional stdlib extraction of article centerlines and public archive windows.

Sazhin et al., 10.1149/2.0431701jes, Figures 3, 5 and 6.
Sturm et al., 10.4121/14060678, Fig04 files a and c.
Both CC BY 4.0. Also McCoy US10295606B2 Fig. 2 (patent grant). See SOURCES.md for attribution, transformations and checks.
"""
import argparse
from bisect import bisect_left
import hashlib
import json
from pathlib import Path
import re
from statistics import median
from zipfile import ZipFile
import zlib

HERE = Path(__file__).resolve().parent
STREAMS = {101: "cd01254a7b849be9f87eb21ec9a0e1d25c595b26aa8dc5c37a3e4b8561198c13",
           122: "4ef0031a4b04f521a70e7108464cc464ed0e9b00d36d15d92cc47c266405ab9e"}
ARCHIVE = "6e660bf7c811e8115c21c0f775e3266f58b92286eecf02571989a64e6c1145de"
# page object, x origin and width, x scale, y origin and height, y base and extent, inclusive lines
AXES = {
    'fig5_mV': (122, 93.098, 166.510, 4000, 615.486, 96.125, 4191, 6,
                {'open': (70, 3686), '3227': (3696, 6720), '990': (6730, 7807), '555': (7817, 8516)}),
    'fig6_mA': (122, 81.874, 180.697, 8000, 82.191, 92.770, -20, 30,
                {'990': (8929, 14021), '3227': (14031, 20569), 'open': (20579, 28304), '555': (28314, 32781)}),
    'fig3_mA': (101, 81.203, 178.389, 6000, 601.951, 109.669, -10, 12,
                {'blue': (5655, 11234), 'thin': (68, 5645)}),
}
TIMES = {
    'fig5_mV': [100, 150, 200, 250, 290, 360, 390, 420, 450, 480, 540, 600, 660],
    'fig6_mA': [240, 300, 360, 420, 450, 480, 600, 900, 1200, 1800, 2400, 3000, 3600, 4200],
    'fig3_mA': [240, 300, 450, 600, 900, 1200, 1800, 3600, 4200],
}
SHIFTS = [-10, -5, -3, -2, -1, 0, 1, 2, 3, 5, 10]


def check_sha(data, expected):
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f"Changed source, expected SHA-256 {expected}")


def page(pdf, n):
    # Cover sheet changes between fetches. Never interpret unmatched page content.
    p = re.search(rb'\b' + str(n).encode() + rb' 0 obj\b(.{0,320}?)stream\r?\n', pdf, re.S)
    if p is None:
        raise ValueError(f"Missing PDF stream {n}")
    data = zlib.decompress(pdf[p.end():])
    check_sha(data, STREAMS[n])
    return data.decode('latin1').splitlines()


def vertices(lines, first, last):
    # These pinned paths are Beziers. The final coordinate of c, v or y is the
    # new endpoint. q begins a translated path. S ... cm translates again.
    xx = yy = 0
    raw = []
    for line in lines[first-1:last]:
        s = line.split()
        if not s:
            continue
        if s[0] in ('q', 'S') and s[1:5] == ['1', '0', '0', '1']:
            if s[0] == 'q':
                xx = yy = 0
            xx += float(s[5])
            yy += float(s[6])
            x, y = xx, yy
        elif s[-1] in ('c', 'v', 'y'):
            x, y = xx + float(s[-3]), yy + float(s[-2])
        elif s[-1] == 'm' and not raw:  # first point of absolute-coordinate thin path
            x, y = map(float, s[:2])
        else:
            continue
        if not raw or x > raw[-1][0] + .002:  # ignore overlaps at stroke joins
            raw.append((x, y))
    return raw


def line(p, t):
    i = bisect_left(p, (t, -float('inf')))
    if not 0 < i < len(p):
        raise ValueError("Window outside trace")
    a, x = p[i-1]
    b, y = p[i]
    return x + (t-a) * (y-x) / (b-a)


def window(p, t):
    return round(median(line(p, j) for j in range(t-59, t+1)), 7)


def discontinuity_times(switch, spacing):
    return [round(switch+30+j*spacing/2) for j in (-3, -1, 1, 3)]


def sazhin(path):
    pdf = path.read_bytes()
    pages = {n: page(pdf, n) for n in STREAMS}
    results = {'time_shifts_s': SHIFTS}
    for name, spec in AXES.items():
        n, x0, dx, seconds, y0, dy, bottom, span, labels = spec
        out = results[name] = {}
        points = {}
        for label, bounds in labels.items():
            p = points[label] = [((x-x0) * seconds / dx, bottom + (y-y0) * span / dy)
                                 for x, y in vertices(pages[n], *bounds)]
            record = out[label] = {'vertices': len(p), 'last_s': round(p[-1][0], 3),
                                   'last_ordinate': round(p[-1][1], 6),
                                   'median': {str(t): window(p, t) for t in TIMES[name]}}
            if name == 'fig6_mA':
                record['sliding_240_to_600'] = [window(p, t) for t in range(240, 601)]
            for t in ([290, 600] if name == 'fig5_mV' else [240, 300, 600]):
                record['shift_' + str(t)] = [window(p, t + d) for d in SHIFTS]
            if name == 'fig5_mV':
                record['local_windows'] = {
                    f'{switch}_{step}': [window(p, t) for t in discontinuity_times(switch, step)]
                    for switch in (150, 300) for step in (61, 65, 70, 75)}
            else:
                record['first_positive_vertex_s'] = round(next(x for x, y in p if y > 0), 2)
                positive = 0
                for t in range(1, int(p[-1][0])+1):
                    positive = (positive + 1) if line(p, t) > 0 else 0
                    if positive >= 30:
                        record['first_30_positive_end_s'] = t
                        break
        if name == 'fig3_mA':
            if len(points['blue']) != len(points['thin']):
                raise ValueError("Fig. 3 vertex pairing changed")
            diff = [b-a for (_, a), (_, b) in zip(points['thin'], points['blue'])]
            results['fig3_blue_minus_thin_mA'] = [round(min(diff), 6), round(max(diff), 6)]
    return results


# Keep the density of the original sampling for these raw readouts. Multiple
# staircase traces are concatenated in plot order and reset the time coordinate.
DURATION = [.01, .02, .05, .1, .2, .5, 1, 2, 5, 10, 20, 50, 100, 200, 400]
LAGS = [-.005, 0, .005]


def segments(f):
    last = -float("inf")
    seg = []
    for i, row in enumerate(f):
        if i < 8:  # four guide lines
            continue
        x, y = map(float, row.split())
        if x < last:
            yield seg
            seg = []
        last = x
        if 0 <= x <= 481:
            seg.append((x, y))
    yield seg


def sturm(path):
    check_sha(path.read_bytes(), ARCHIVE)
    out = {'window_start_s': DURATION, 'voltage_lags_s': LAGS}
    with ZipFile(path) as z:
        for tag in 'ac':
            out[tag] = []
            with z.open('Fig04/Fig04' + tag + '.txt') as f:
                for s in segments(f):
                    rec = {'peak': max(y for _, y in s)}
                    for lag in ([0] if tag == 'a' else LAGS):
                        med = rec[str(lag)] = []
                        for t in DURATION:
                            i = bisect_left(s, (t+lag, -float('inf')))
                            j = bisect_left(s, (1.2*t+lag, -float('inf')))
                            med.append(round(median(y for _, y in s[i:j]), 8) if j > i else None)
                    out[tag].append(rec)
    return out


def mccoy(path):
    """US10295606B2 Fig. 2. One clockwise rotation, then an affine deskew.

    Keep the full vertical extent of ink in each window. The two ink groups
    are the normal traces (four, mutually unresolved) and the 100 ohm trace.
    """
    pbm = path.read_bytes()
    check_sha(pbm, 'fc8a2b60b0b605ab40adae5dca97cf91085ab6660a6ecdd96321bfd516b45f56')
    mask = pbm.split(b'\n', 2)[-1]
    if len(mask) != 320*3300:
        raise ValueError('different raster')
    det = 1468*682+6*14
    out = {}
    for t in (240, 300, 600, 840):
        ink = []
        x0 = int(911+1468*t/1800)
        for x in range(x0-72, x0+12):
            for y in range(690, 1400):
                if not mask[320*(3299-x)+y//8] & (128 >> (y % 8)):
                    continue
                seconds = 1800*(682*(x-911)-6*(y-1397))/det
                ma = 35*(-14*(x-911)-1468*(y-1397))/det
                # 3 px horizontal guard. Exclude very top ticks. Bottom ticks
                # can only lower the normal minimum, which we set to zero.
                if t-64 <= seconds <= t+4 and 0 <= ma <= 33.5:
                    ink.append(ma)
        ink.sort()
        i = max(range(1, len(ink)), key=lambda j: ink[j]-ink[j-1])
        out[str(t)] = dict(pixels=len(ink), normal_high=round(ink[i-1], 6),
                           loaded_low=round(ink[i], 6), loaded_high=round(ink[-1], 6))
    return out


def dump(data):
    return json.dumps(data, indent=2, sort_keys=True) + '\n'


if __name__ == '__main__':
    cmd = argparse.ArgumentParser(description=__doc__)
    cmd.add_argument('--pdf', type=Path)
    cmd.add_argument('--pbm', type=Path)
    cmd.add_argument('--zip', type=Path)
    cmd.add_argument('--write', action='store_true', help='replace derived windows')
    args = cmd.parse_args()
    if not (args.pdf or args.zip or args.pbm):
        cmd.error('specify --pdf PATH or --zip PATH or --pbm PATH')
    for fn, path in [(sazhin, args.pdf), (sturm, args.zip), (mccoy, args.pbm)]:
        if path:
            output = HERE / (fn.__name__ + '.json')
            raw = dump(fn(path))
            if args.write:
                output.write_text(raw)
            if raw != output.read_text():
                raise SystemExit('Divergence in ' + output.name)
            print('Verified', output.name)
