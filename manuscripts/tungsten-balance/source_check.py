"""Cross-check inputs to the wash calculation. No downloads or image exports.

Run without arguments for the derived-data checks, or pass the directory
with the three original PMC files to repeat the native PDF extraction.
"""
import argparse
import csv
from hashlib import sha256
from io import StringIO
from math import pi
from pathlib import Path
from statistics import median
from xml.etree import ElementTree

HERE = Path(__file__).resolve().parent
REDOX = HERE.parents[1] / 'projects/frontiers/oxygen/validation/redox'
TABLE = HERE / 'source_endpoints.csv'
MAIN = 'PMC13715697.1.pdf'
XML = 'PMC13715697.1.xml'
SI = 'sciadv.aei9538_sm.pdf'
FILES = {
    MAIN: 'dd7bfcec1abf45eef8f106bdc450c740fe5dcd70eca47b4bc0d4fdcc1cb97310',
    XML: '7098471870c305ce6fe314853be9050c363169034eb32d0f8792c1a84b6da9b2',
    SI: 'a15f8e746ab9a78e9e6ce0d617bbf9977439c017e248409e3a5625e0ae58ac77',
}
SERIES = {
    17: {'B16': 'blue', 'C16': 'orange', 'W16': 'red'},
    18: {'B17': 'red', 'D17': 'blue'},
}


def check(condition, message):
    if not condition:
        raise ValueError(message)


def rows(file):
    with file.open(encoding='utf8', newline='') as stream:
        return list(csv.DictReader(stream))


def extract_page(pdf, page):
    """Detect the frame and trace centres without using wash_anchors.csv."""
    import fitz
    import numpy as np

    ((image, alpha, *_),) = pdf[page - 1].get_images()
    pix = fitz.Pixmap(pdf, image)
    h, w = pix.height, pix.width
    data = np.frombuffer(pix.samples, 'uint8').reshape(h, w, 3).astype(float)
    if alpha:
        mask = np.frombuffer(fitz.Pixmap(pdf, alpha).samples, 'uint8')
        data = 255 + (data - 255) * (mask.reshape(h, w, 1) / 255)
    black = data.max(axis=2) < 100
    xs = np.flatnonzero(black.sum(axis=0) > h / 2)
    ys = np.flatnonzero(black.sum(axis=1) > w / 2)
    x0 = median(xs[xs < w / 2])
    x300 = median(xs[xs > w / 2])
    bottom = int(min(ys[ys > h / 2]))
    r, g, b = data.transpose(2, 0, 1)
    masks = {
        'blue': b - r > 50,
        'orange': (r - b > 60) & (g - b > 43),
        'red': (r - b > 60) & (r - g > 50) & (g - b < 43),
    }
    for name, colour in SERIES[page].items():
        centres = []
        for y in range(bottom - 12, bottom):
            x = np.flatnonzero(masks[colour][y])
            x = x[(x > x0) & (x < x300)]
            check(len(x) >= 1 and max(x) - min(x) < 10, f'{name} at {y}')
            centres.append(median(x))
        for n in (3, 6, 12):
            yield [name, colour, page, w, h, f'{x0:.2f}', f'{x300:.2f}', bottom,
                   n, f'{median(centres[-n:]):.2f}']


def extract(folder):
    import fitz

    for name, digest in FILES.items():
        check(sha256((folder / name).read_bytes()).hexdigest() == digest, name)
    doc = ElementTree.parse(folder / XML)
    article = ' '.join(''.join(doc.getroot().itertext()).split())
    for item in ('10 mm diameter', '10 mg of cathode composite', '60:37:3',
                 '7.64 mg cm−2', '1 C corresponds to 200 mA g−1',
                 '6 wt% to LRMO', '(NH4)10H2(W2O7)6', '50 MPa'):
        check(item in article, item)
    with fitz.open(folder / SI) as pdf:
        s2 = ' '.join(pdf[31].get_text().split())
        check('Mn as 0.540' in s2, 'Mn convention')
        for name, row in zip(('LRMO', 'C-LRMO', 'W-LRMO@Spinel'),
                             rows(REDOX / 'wash_icp.csv'), strict=True):
            fields = [row[k] for k in ('Li', 'Mn', 'Co', 'Ni', 'W')]
            check(' '.join([name] + fields) in s2, name)
        output = StringIO()
        writer = csv.writer(output, lineterminator='\n')
        writer.writerow(('series', 'colour', 'pdf_page', 'width_px', 'height_px',
                         'axis0_px', 'axis300_px', 'bottom_px', 'n_rows',
                         'centre_px', 'q_native_mAh_g'))
        for p in SERIES:
            for row in extract_page(pdf, p):
                a, b, x = map(float, (row[5], row[6], row[9]))
                writer.writerow([*row, f'{300 * (x - a) / (b - a):.8f}'])
    print('Original PMC article, methods, Table S2 and native images checked.')
    return output.getvalue()


def compare():
    # Match the separate rendered-coordinate analysis only after extraction.
    end, = [r for r in rows(REDOX / 'wash_anchors.csv') if r['y_px'] == '346']
    registered, deviations = {}, []
    for row in rows(TABLE):
        name, n = row['series'], int(row['n_rows'])
        check(SERIES[int(row['pdf_page'])][name] == row['colour'], name)
        a, b, x = map(float, (row['axis0_px'], row['axis300_px'], row['centre_px']))
        q = 300 * (x - a) / (b - a)
        check(row['q_native_mAh_g'] == f'{q:.8f}', 'native scaling')
        left, right = (121., 406.) if name.endswith('16') else (139.5, 423.5)
        target = 300 * (float(end[name]) - left) / (right - left)
        deviations.append(abs(q - target))
        check((name, n) not in registered, 'duplicate endpoint')
        registered[name, n] = q
    check(set(registered) == {(s, n) for page in SERIES.values() for s in page
                              for n in (3, 6, 12)}, 'incomplete endpoint table')
    print('Largest absolute change from rendered coordinates, mAh/g',
          round(max(deviations), 6))
    check(max(deviations) < 1.0, 'endpoint shift exceeds check tolerance')
    for n in (3, 6, 12):
        before = registered['C16', n]
        after = registered['W16', n]
        print(f'Last {n} rows. C and W {before:.4f}, {after:.4f} mAh/g. '
              f'Equal-charge loss {100 * (1 - before / after):.5f}%')

    # Independent input-dose ceiling for Li2WO4 from the stated precursor.
    h, n, w, o, li = 1.008, 14.007, 183.84, 15.999, 6.94
    precursor = 42 * h + 10 * n + 12 * w + 42 * o
    max_salt = 6 * 12 * (2 * li + w + 4 * o) / precursor
    favorable = 1 - (float(end['C16']) - 121 + 5) / (float(end['W16']) - 121 - 5)
    print(f'Nominal powder loading {10 * 0.60 / (pi * 0.5**2):.6f} mg/cm².')
    print(f'Maximum salt {max_salt:.6f} g per 100 g pristine oxide. '
          f'Pre-wash mass ceiling at the wide limit {max_salt / favorable:.6f} g.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path, nargs='?')
    parser.add_argument('--write', action='store_true', help='regenerate the native endpoint CSV')
    args = parser.parse_args()
    if args.write and not args.folder:
        parser.error('--write requires the original files')
    if args.folder:
        table = extract(args.folder)
        if args.write:
            TABLE.write_text(table, encoding='utf8')
        check(TABLE.read_text(encoding='utf8') == table, 'native endpoints changed')
    compare()
