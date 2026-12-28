"""Numerical markers from two PDFs. Raw files remain outside the repository."""
from pathlib import Path
from hashlib import sha256
from statistics import median
from math import floor, ceil
import os
import io

ROOT = Path(__file__).resolve().parent
SHA = {'h5d.pdf': '44e6fdcd994bbdfc9925a10599489ea31f99482ed9b84dc82c41298edd631b14',
       'n.pdf': '12ab775b1d70d6afa7a1570a370fca3be2361cb6d74b9030720596ab2ec48a7d'}


def raster(folder, file, xref):
    import pymupdf
    from PIL import Image
    import numpy as np
    data = (Path(folder)/file).read_bytes()
    if sha256(data).hexdigest() != SHA[file]:
        raise ValueError('Unexpected source PDF')
    doc = pymupdf.open(stream=data, filetype='pdf')
    image = Image.open(io.BytesIO(doc.extract_image(xref)['image'])).convert('RGB')
    return np.asarray(image, dtype=int)


def abe(folder):
    import numpy as np
    img = raster(folder, 'h5d.pdf', 248)
    assert img.shape == (1401, 1141, 3)
    r, g, b = img.transpose(2, 0, 1)
    red = (r>g+65)&(r>b+60)&(g<165)&(b<180)
    blue = (b>g+40)&(b>r+40)
    green = (g>r+30)&(g>b+30)
    yellow = (r>b+55)&(g>b+40)
    magenta = (r>g+60)&(b>g+55)
    rows = ['case,charge_x,charge_zero,charge_250,discharge_x,discharge_zero,discharge_250,ice_y']
    for n, (name, x, mask) in enumerate(zip(
        ('RL0', 'RL38', 'RL57', 'RL75', 'RL95', 'RL113'),
        (122, 201, 280, 357, 436, 512),
        (None, red, blue, green, yellow, magenta), strict=True)):
        bar = img[758:1069, x-9:x+9]
        valid = bar.max(2)<130 if not n else np.ptp(bar, axis=2)>40
        ice = 758 + np.flatnonzero(valid.mean(1)>.8)[0]
        if n:
            charge = 370 + np.where(mask[430:438,370:449])[1].max()
            discharge = 900 + np.where(mask[684:696,900:970])[1].max()
            rows.append(f'{name},{charge},80,554,{discharge},639,1112,{ice}')
        else:
            # The shaded band separates the endpoints of the zero-preload control.
            band = np.flatnonzero((r[230]>235)&(g[230]<235)&(b[230]<235))
            band = band[(band>190)&(band<500)]
            rows.append(f'{name},{band.max()},81,558,{band.min()},81,558,{ice}')
    a = raster(folder, 'h5d.pdf', 120)
    r, g, b = a.transpose(2, 0, 1)
    last = 390 + np.where(((g>r+30)&(g>b+30))[295:302,390:470])[1].max()
    assert last == 432  # Fig. 1a lower green endpoint, 0..900 on columns 70..516.
    return '\n'.join(rows)+'\n'


def ham(folder):
    import numpy as np
    a = raster(folder, 'n.pdf', 91)
    r, g, b = a.transpose(2, 0, 1)
    black = (r<90)&(g<90)&(b<90)
    pink = (r>150)&(b>150)&(g<140)
    def lines(mask, left, right):
        # Crop below the charge locus and above lower axis/legend.
        centers = []
        for x in range(left, right+1):
            hits = np.flatnonzero(mask[205:402,x])+205
            assert len(hits) and max(hits)-min(hits) < 14
            centers.append(median(hits))
        return min(centers), max(centers)
    rows = ['normalized_Si,scale_error_pct,black_low_y,black_high_y,pink_low_y,pink_high_y']
    for q in (.55, .75):
        for delta in (0, 3, 5, 8):
            def left(z): return floor(145+585*z)-2
            def right(z): return ceil(145+585*z)+2
            dark = lines(black, left(q), right(q))
            lo = left(q/(1+delta/100))
            hi = right(q/(1-delta/100))
            colored = lines(pink, lo, hi)
            rows.append(','.join(map(str, (q,delta,*dark,*colored))))
    # Fig. 3a independent steady current rows near the end of each trace.
    a = raster(folder, 'n.pdf', 90)
    for y0, y1, expected in [(415,440,433), (282,310,294),(178,198,187),(150,176,165)]:
        q = np.flatnonzero(np.min(a[y0:y1,445:552],axis=2).mean(axis=1)<170)+y0
        assert abs(float(median(q))-expected)<2
    return '\n'.join(rows)+'\n'


def generate(src):
    for fn in (abe, ham):
        (ROOT/(fn.__name__+'_markers.csv')).write_text(fn(src))


def patent_figure(grant):
    """Optional graphic cross-check of the two adjacent points in the grant."""
    import numpy as np
    import pymupdf
    data = Path(grant).read_bytes()
    if sha256(data).hexdigest() != '4af71078384b5f656b505bf570f97ff1d7f9a3d9429ea7ddc33700b773745d07':
        raise ValueError('Use the pinned grant scan')
    pix = pymupdf.open(stream=data, filetype='pdf')[5].get_pixmap(colorspace=pymupdf.csGRAY)
    panel = np.frombuffer(pix.samples, dtype=np.uint8).reshape((3300,2560))
    for x,y in [(804,1516), (814,1452)]:
        b = panel[y-24:y+25,x-24:x+25]<50
        col = x + np.median(np.flatnonzero(b.sum(0)>21))-24
        row = y + np.median(np.flatnonzero(b.sum(1)>21))-24
        yield 100*(col-640)/(2017-640), 250*(2172-row)/(2172-1333)


def siller(folder):
    import pymupdf
    import zipfile
    from xml.etree import ElementTree
    from unicodedata import normalize
    folder = Path(folder)
    primary = (folder/'s1.pdf').read_bytes()
    si = folder/'s1s.docx'
    if sha256(primary).hexdigest() != 'bb2d21b13662ed5f9e4bf4340330c6b8867b92e15798b24c53521cee9c6f2369':
        raise ValueError('Use the pinned Siller PDF')
    if sha256(si.read_bytes()).hexdigest() != '34e55a565a32a42e0d5150d5e518bc49019ee9ab2e8f0fa2c52476b2edd90fa5':
        raise ValueError('Use the pinned Siller supporting file')
    pages = pymupdf.open(stream=primary, filetype='pdf')
    text = normalize('NFKC',' '.join(' '.join(p.get_text() for p in pages).split()))
    assert '86 mAh g−1 normalized on the LPS mass' in text
    assert '96 % of the maximum specific capacity of 149 mAh g−1 is al- ready reached at 3.4 V' in text
    with zipfile.ZipFile(si) as f:
        s = ''.join(ElementTree.fromstring(f.read('word/document.xml')).itertext())
    assert 'normalized to 80 wt% LPS of (a) step 1' in s


if __name__ == '__main__':
    generate(os.environ['F17_ALLOY_SOURCE'])
