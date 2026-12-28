"""Replay four SHA-pinned publications. Store numerical readings only."""
import argparse
import csv
from hashlib import sha256
from io import BytesIO, StringIO
from pathlib import Path
import re
from urllib.request import urlopen

import numpy as np
from PIL import Image
import pymupdf
from scipy.signal import find_peaks

ROOT = Path(__file__).resolve().parent
URLS = {
    'eqcm': ('https://pmc-oa-opendata.s3.amazonaws.com/PMC11656148.1/PMC11656148.1.pdf',
             '3f5e4ddaab0af67ad540d368334025fd91c10148ea4641ee71cc175a036f77b7'),
    'xrd': ('https://www.osti.gov/servlets/purl/1839016',
            '1e339d8b4483392efd0e149ab7cc5312576c98332b1ee37b645fbb28de0a5c44'),
    'xrdSI': ('https://ndownloader.figshare.com/files/28753957',
              'f47cdf4c4609f7c8a57abcd199677a13695a5a7435bfeab4dd86f7ab203eb4f7'),
    'crmn': ('https://www.osti.gov/servlets/purl/1756770',
             '6cb7b2f8d7ef39525f1ac27578843732cf0e7fe22103781f1b3dad15e337f555')
}


def doc(k, folder):
    url, digest = URLS[k]
    if folder:
        raw = (folder/(k+'.pdf')).read_bytes()
    else:
        with urlopen(url, timeout=45) as response:
            raw = response.read(8_000_000)
    if sha256(raw).hexdigest() != digest:
        raise ValueError('Source changed ' + url)
    return pymupdf.open(stream=raw, filetype='pdf')


def image_data(pdf, n):
    im = pdf.extract_image(n)
    rgb = np.array(Image.open(BytesIO(im['image'])).convert('RGB'), dtype=float)
    if not im['smask']:
        return rgb, None
    alpha = np.array(Image.open(BytesIO(pdf.extract_image(im['smask'])['image'])), dtype=float)
    return np.rint(255-(255-rgb)*alpha[:,:,None]/255), alpha


def levels(alpha, lo, hi):
    a = alpha[:,lo:hi].mean(axis=1)
    p = find_peaks(a, prominence=30, distance=4)[0]
    p = p[(p>145)&(p<748)]
    if len(p) != 106:
        raise ValueError('Trace count changed')
    return [np.average(np.arange(j-2, j+3), weights=a[j-2:j+3]) for j in p[::-1]]


def edge(mask, base, rise, threshold):
    # Move above each trace's own baseline, then inward from the outside.
    y = base-rise
    j = int(y)
    row = mask[j]*(1-y+j) + mask[j+1]*(y-j)
    above = row > threshold
    pair = np.flatnonzero(above[:-1] & above[1:])
    if len(pair) == 0:
        raise ValueError('missing edge')
    return int(pair[0])


def trace440(pdf):
    _, a = image_data(pdf, 38)
    for i,(l,r) in enumerate(zip(levels(a,445,474),levels(a,678,715))):
        row = dict(trace=i, left_base=l, right_base=r,
                   hour=(748.38-.5*(l+r))*50/(748.38-156.43))
        for rise in (2.5, 2.8, 3.1):
            for h in (135,165,195):
                left = 464 + edge(a[:,464:579],l,rise,h)
                right = 706 - edge(a[:,706:553:-1],r,rise,h)
                row[f'mid{int(10*rise)}_{h}'] = (left+right)*.5
                if rise == 2.8 and h == 165:
                    row['left_px'], row['right_px'] = left, right
        yield row


def sites(pdf, idx):
    rgb, _ = image_data(pdf, idx)
    red,green,blue = rgb.transpose(2,0,1)
    lattice = (np.ptp(rgb,axis=2)<40) & (rgb.max(axis=2)<115)
    voltage = (red-blue>110)&(red-green>110)
    if idx == 40:
        base, pxhr = 641, 13.30
        windows = [(617,854,649,.6,850), (885,1120,922,0,850)]
    elif idx == 45:
        base, pxhr = 424, 395/45
        windows = [(405,563,434,.6,560),(587,739,608,0,560),(763,911,816,0,560)]
    else:
        base, pxhr = 422, 395/45
        windows = [(404,561,427,.6,560),(584,737,606,0,560),(761,912,785,.1,560)]

    def read(mask, y, lo, hi, zero, offset, scale):
        xs = np.flatnonzero(mask[y,lo:hi])
        return (np.median(xs)+lo-zero)/scale+offset if len(xs) else ''

    channel = {h:(blue-red>h)&(blue-green>h) for h in (40,70,100)}
    for j in range(base-1, int(base-46.95*pxhr), -1):
        out = dict(row=j, hour=(base-j)/pxhr)
        if idx == 40:
            out['lattice_A'] = read(lattice,j,341,583,372,8.36,3815)
            out['voltage_V'] = read(voltage,j,77,307,199.5,0,79.)
        for h,mask in channel.items():
            for site, w in zip(('a','c','d'), windows):
                out[site+str(h)] = read(mask,j,*w)
        yield out


def overlap(si):
    # S5 upper right inset. No assignment of colors to times.
    rgb, _ = image_data(si,52)
    r,g,blue = rgb.transpose(2,0,1)
    for h in (60,90,120):
        for mask, color in (((r-g>h)&(r-blue>h),'red'), (rgb.max(axis=2)<h,'black')):
            for y in (239,243,247):
                x = np.where(mask[y-7:y+8,964:1011])[1]+964
                a, b = np.median(x[x<987]), np.median(x[x>=987])
                row = dict(color=color, threshold=h, half_height_row=y,
                           lo_px=a, hi_px=b, center_px=(a+b)/2, width_deg=(b-a)/216)
                if not np.isfinite(row['width_deg']):
                    raise ValueError('missing SI contour')
                yield row


def records(main,si,old):
    def words(page):
        return ' '.join(page.get_text().split())

    def record(key, raw):
        return {'name':key, 'value':float(raw)}

    vals = re.search(r'pristine (\d\.\d+)\(\d\) .*?charged (\d\.\d+)\(\d\) '
                     r'.*?discharged (\d\.\d+)\(\d\)', words(old[3]))
    for name,val in zip(('pristine','charged','discharged'), vals.groups()):
        yield record('Kwon_'+name+'_A',val)
    for ion in ('Mn','Cr'):
        vals = re.search(r'Mg/'+ion+r' (\S+) (\d\.\d+)\(\d\) (\S+) (\d\.\d+)\(\d\)',words(si[1]))
        for name, val in zip(('neutron_Rwp','neutron_inversion','Xray_Rwp','Xray_inversion'),
                             vals.groups()):
            yield record(ion+'_'+name,val)
    page = words(main[3])
    yield record('nominal_mAh_g',re.search(r'nominal cathode capacity of (\S+)',page)[1])
    yield record('current_uA',re.search(r'corresponding to a current of (\S+)',page)[1])
    yield record('wavelength_A',re.search(r'wavelength of (0\.\d+) Å',page)[1])


def render(rows):
    rows = list(rows)
    out = StringIO()
    w = csv.DictWriter(out, fieldnames=list(rows[0]),lineterminator='\n')
    w.writeheader()
    for row in rows:
        w.writerow({k: (round(float(v),6) if isinstance(v,float) else v) for k,v in row.items()})
    return out.getvalue()


def check(folder=None, write=False):
    with doc('xrd',folder) as main, doc('xrdSI',folder) as si, doc('crmn',folder) as old:
        sources = {'traces.csv':trace440(main), 'figure4.csv':sites(main,40),
                   'free.csv':sites(si,45), 'fixed.csv':sites(si,46),
                   'profiles.csv':overlap(si), 'published.csv':records(main,si,old)}
        for name, rows in sources.items():
            text = render(rows)
            if write:
                (ROOT/name).write_text(text)
            if text != (ROOT/name).read_text():
                raise ValueError('Source mismatch '+name)
    # Fig. 2b values in eqcm_legend.csv are manual readings. Check source
    # identity and figure only. No OCR claim.
    with doc('eqcm',folder) as extra:
        if 8 not in [x[0] for x in extra[3].get_images()]:
            raise ValueError('Check Fig. 2b legend')
    return len(sources)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--folder',type=Path)
    p.add_argument('--write',action='store_true')
    args = p.parse_args()
    print(check(args.folder, args.write), 'source tables checked')
