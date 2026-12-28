"""Accounting by mass for Yuca et al. Fig. 6d. Standard library after digitization."""
import argparse
import csv
import io
from hashlib import sha256
from pathlib import Path

HERE = Path(__file__).resolve().parent
CYCLES = tuple(range(10,101,10))
SOURCES = {
    'ao5c04052_0006.jpg':'f11b0e695d6dfb6ba924445bd5ea704c6e9d97d1123152c7242721ce6e36835d',
    'ao5c04052_si_001.pdf':'cceae54b3c4523e621607020758c575ecc1591740724165a7e32f42454118965',
    'PMC12332679.1.xml':'16fd4a4f100607a169a375aa069f5f0a4e5266a4f62d2299c63ac3a907706bc2',
}


def extract(root):
    from PIL import Image
    import numpy as np
    for name,digest in SOURCES.items():
        if sha256((root/name).read_bytes()).hexdigest()!=digest:
            raise ValueError(name)
    image = np.asarray(Image.open(root/'ao5c04052_0006.jpg').convert('RGB')).astype(int)
    r,g,b = image.transpose(2,0,1)
    masks = {'SHC10':(r<140)&(g<155)&(b>155)&(b-r>70),
             'SHC25':(r>165)&(b>165)&(g<120)}
    for cycle in CYCLES:
        # Centers of the labeled tick marks on pixel row 493, nearest column.
        x = (417,446,474,502,529,558,586,614,642,670)[cycle//10-1]
        for material,mask in masks.items():
            # The legend overlaps x around cycle 70, above both traces.
            top = 368 if cycle==70 else 300
            y = top+np.nonzero(mask[top:480,x-3:min(x+4,674)])[0]
            yield dict(cycle=cycle,material=material,x=x,low_y=int(y.min()),
                       median_y=float(np.median(y)),high_y=int(y.max()))


def contribution_bounds(y10,y25,limit):
    """Lower bounds on q_Si,25 - q_Si,10 at given apparent values."""
    if min(y10,y25,limit)<0:
        raise ValueError('negative charge')
    s,t = .70,.55
    independent = max(0.,y25-limit*(1-t)/t)-y10
    # SHC has the largest contrast per unit of either charge budget.
    shc = min(limit,y10*s/.10,y25*t/.25)
    other = min(limit,(y10*s-.10*shc)/.20,(y25*t-.25*shc)/.20)
    common = y25-y10-(.25/t-.10/s)*shc-(.20/t-.20/s)*other
    return independent,common


def report(points):
    def capacity(y):
        return (489-y)*5000/216
    for cycle in CYCLES:
        rows = [r for r in points if int(r['cycle'])==cycle]
        m = {r['material']:r for r in rows}
        a,b = m['SHC10'],m['SHC25']
        y10,y25 = (capacity(float(x['median_y'])) for x in (a,b))
        high10 = capacity(float(a['low_y'])-2)
        low25 = capacity(float(b['high_y'])+2)
        s,t = .70,.55
        bound = low25-high10
        yield dict(cycle=cycle,apparent10=y10,apparent25=y25,high10=high10,low25=low25,
                   dry10=s*y10,dry25=t*y25,dry_ratio=t*y25/(s*y10),
                   dry_ratio_floor=t*low25/(s*high10),
                   nuisance_break_ind=max(0.,bound)*t/(1-t),
                   **{f'gain_{kind}_{K}':gain for K in (500,1000,1500,2000)
                      for kind,gain in zip(('ind','common'),contribution_bounds(high10,low25,K))})


def table(rows):
    rows = list(rows)
    f = io.StringIO()
    w = csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
    w.writeheader()
    for row in rows:
        w.writerow({k:f'{v:.6f}' if isinstance(v,float) else v for k,v in row.items()})
    return f.getvalue()


def run(source=None,write=False):
    pixels,results = HERE/'pixels.csv',HERE/'bounds.csv'
    if source is not None:
        actual = table(extract(source))
        if write:
            pixels.write_text(actual)
        elif pixels.read_text()!=actual:
            raise ValueError('changed color samples')
    points = list(csv.DictReader(pixels.read_text().splitlines()))
    output = table(report(points))
    if write:
        results.write_text(output)
    elif results.read_text()!=output:
        raise ValueError('changed bounds')
    print('Checked ten SHC10 and SHC25 comparisons.')


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source',type=Path)
    p.add_argument('--write',action='store_true')
    a = p.parse_args()
    run(a.source,a.write)
