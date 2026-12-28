"""Reconstruct source curves in memory. No paper, image or detector traces are redistributed."""
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from urllib.request import urlopen

import numpy as np

OA = "https://pmc-oa-opendata.s3.amazonaws.com/PMC5115418.1/"
FILES = {
    "PMC5115418.pdf": (OA+"PMC5115418.1.pdf",
                       "83d4aeef8b1069fd7ee97fa4df559d9e8ddf4d1cf0a1a8cd37926082d2acb2fe"),
    "okSI.pdf": (OA+"ADVS-2-0d-s001.pdf",
                 "668fb22482975005036447a052ad2c820185abe5b3a3316555e19fc0873dfb3b"),
    "crmn.pdf": ("https://www.osti.gov/servlets/purl/1756770",
                 "6cb7b2f8d7ef39525f1ac27578843732cf0e7fe22103781f1b3dad15e337f555"),
}


def documents(folder, fetch=False):
    import pymupdf
    folder = Path(folder)
    for name,(url,digest) in FILES.items():
        path = folder/name
        if fetch and not path.exists():
            with urlopen(url,timeout=90) as request:
                data = request.read()
            if sha256(data).hexdigest() != digest:
                raise ValueError('unrecognized document '+name)
            folder.mkdir(parents=True,exist_ok=True)
            path.write_bytes(data)
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError('wrong version '+name)
    with pymupdf.open(folder/"PMC5115418.pdf") as f:
        traces = okamoto(f[3].get_drawings())
    with pymupdf.open(folder/"okSI.pdf") as f:
        page = next(p.get_text() for p in f if '72.65' in p.get_text())
        for term in ('8.1378', '27.35', '8.156', '72.65', '8.5027'):
            if term not in page:
                raise ValueError("table S1 mismatch")
    with pymupdf.open(folder/"crmn.pdf") as f:
        from PIL import Image
        images = [np.asarray(Image.open(BytesIO(f.extract_image(n)['image'])).convert('RGB'))
                  for n in (7,16)]
        if [r.shape[:2] for r in images] != [(1869,1791),(1221,1824)]:
            raise ValueError("Kwon figure geometry")
    return traces, images


# Okamoto Fig. 3 panel, host. Trace labels describe separate samples or treatments.
# Sequence of PDF drawing indices for XRD and XANES. Tick values and page coordinates.
SERIES = {
    "MgCo2O4": (((2,68.80,3/(164.887-68.8)),(7690,191.125,70/(284.505-191.125))),
                [('initial',[52],[243]), ('D120',[53],[244]), ('D210',[55],[245,246]),
                 ('recharge_after_D120',[54],[247])]),
    "Co3O4": (((2,308.554,3/(411.031-308.554)),(7690,435.477,70/(531.128-435.477))),
              [('initial',[1585,1586,1587],[1287,1288]),
               ('D200',[1588,1589,1590,1591,1592],[1289,1290])]),
    "MgMn2O4": (((1,65.286,3/(153.111-65.286)),(6520,191.675,60/(279.439-191.675))),
                [('initial',[158,159,160],[538]), ('D140',[161,162,163],[539]),
                 ('charge',[164,165,166,167,168],[540])]),
    "MgFe2O4": (((2,312.762,3/(403.193-312.762)),(7090,428.845,70/(524.101-428.845))),
                [('initial',[906],[971,972]), ('D235',[907],[973,974])]),
}

ENERGY = dict(MgCo2O4=(7720.,7730.), Co3O4=(7720.,7730.), MgMn2O4=(6550.,6560.),
              MgFe2O4=(7124.,7134.), MgCrMnO4=(6557.,6562.))


def okamoto(drawings):
    def curve(group, calibration):
        lo, x0, scale = calibration
        points = [e[1] for i in group for e in drawings[i]['items']]
        points += [drawings[group[-1]]['items'][-1][-1]]
        x, y = np.array(points).T
        x, unique, count = np.unique(x, return_inverse=True, return_counts=True)
        return (x-x0)*scale+lo, -np.bincount(unique,weights=y)/count
    return {host: {name:(*curve(ix,cx), *curve(ie,ce)) for name,ix,ie in rows}
            for host,((cx,ce),rows) in SERIES.items()}


def ink(img, box, state, setting, connected=False):
    """Column quantiles of selected ink, largest connected component for whole-pattern XRD."""
    from scipy.ndimage import label
    x1,y1,x2,y2 = box
    threshold, percentile = setting
    pixels = img[y1:y2,x1:x2].astype(float)
    r,g,b = pixels.transpose(2,0,1)
    if state=='P':
        mask = (np.ptp(pixels,axis=2)<30)&(np.max(pixels,axis=2)<245-.6*threshold)
    elif state=='C':
        mask = r-np.maximum(g,b)>threshold
    elif state=='D':
        mask = (b-r>threshold)&(b-g>threshold/3)
    else:
        raise ValueError('unknown state')
    if connected:
        labels,_ = label(mask,np.ones((3,3)))
        mask = labels == np.bincount(labels.ravel())[1:].argmax()+1
    columns = np.where(mask.any(0))[0]
    # Vectorized order statistic, linearly interpolating the two nearest ink positions.
    j = (mask[:,columns].sum(0)-1)*percentile/100
    rank = np.cumsum(mask[:,columns],axis=0)
    low, high = (rank>np.floor(j)).argmax(0), (rank>np.ceil(j)).argmax(0)
    return x1+columns, -y1-low-(high-low)*(j-np.floor(j))


def kwon(images, setting=(90,50)):
    """Kwon Figs. 2b and 3b. Output q (inverse angstroms) and E (eV)."""
    xrd, spectrum = images
    runs = {}
    for tag,(y1,y2),name in zip('PCD',[(302,420),(155,300),(22,170)],
                                ['initial','charge','remagnesiated']):
        x,y = ink(xrd,(822,y1,1737,y2),tag,setting,True)
        q = 4*np.pi/.412834*np.sin(np.deg2rad((4+14*(x-821)/916)/2))
        x,z = ink(spectrum,(1235,55,1546,398),tag,setting)
        e = 6540+(x-1131)/18.04
        runs[name] = (q,y,e,z+493)
    return runs


def enlarged(images, state, name, setting=(90,50)):
    x1,x2,black = {'311':(1013,1190,706),'400':(1205,1352,735),'440':(1561,1738,735)}[name]
    y1,y2 = {'D':(492,611),'C':(600,717),'P':(black,818)}[state]
    return ink(images[0],(x1,y1,x2,y2),state,setting,state=='P')


def radial(images, state, setting=(90,50)):
    """Fig. 3d. The common display origin is arbitrary. Use differences and a fixed display span."""
    x, y = ink(images[1],(1196,689,1316,1068),state,setting)
    return (x-1077)/144.4,1106+y
