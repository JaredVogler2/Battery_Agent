"""Two-window test of a common lithiation spectrum. All units are source pixels."""
from pathlib import Path
import argparse
import csv
from hashlib import sha256
from fractions import Fraction as Q
from statistics import median

HERE = Path(__file__).resolve().parent
FILES = {'foss.xml':'a7849ac57d769931b6d9ae7a946560fc565500f61fd76c9264339d94a6d9401b',
         'foss.jpg':'ca21365a9e1f3ae49aa13d6694eb3f766edaba2f5522c4b4e2ce0ccfae4a0e10'}
WINDOWS = (range(476,498), range(517,539))
GROUPS = ('S1','G1')


def extract(root):
    from PIL import Image
    for name, expected in FILES.items():
        if sha256((root/name).read_bytes()).hexdigest()!=expected:
            raise ValueError(name)
    im = Image.open(root/'foss.jpg').convert('RGB')
    yield ['x',*GROUPS]
    for x in range(461,565):
        red, black = [], []
        for y in range(87,188):
            r,g,b = im.getpixel((x,y))
            if r<125 and g<115 and b<120 and r-g<70:
                black.append(y)
            if r-g>90 and r>130:
                red.append(y)
        yield [x]+[str(Q(median(p))) if p else '' for p in (black,red)]


def pixels():
    with (HERE/'spectra.csv').open() as f:
        return {int(row['x']):{g:Q(row[g]) if row[g] else None for g in GROUPS}
                for row in csv.DictReader(f)}


def area(px,g,window,shift,direction):
    total = Q(0)
    for x in window:
        row = px[x+shift][g]
        if row is None:
            row = {-1:150,0:169,1:186}[direction]
        else:
            row += 2*direction
        total += max(0,row-86)
    return total


def ratio(px,g,s,d):
    return area(px,g,WINDOWS[0],s,d)/area(px,g,WINDOWS[1],s,-d)


def bounds(px,stress):
    def endpoint(g,d):
        return d*max(d*ratio(px,g,s,d) for s in range(-stress,stress+1))
    a,b,c,d = [endpoint(g,s) for g in GROUPS for s in (-1,1)]
    return a,b,c,d,max(Q(0),c/(1+c)-b/(1+b))


def table():
    px = pixels()
    yield ['shift_px','shift_mV','S1_center','G1_center','S1_lo','S1_hi','G1_lo','G1_hi',
           'min_distinct_fraction']
    center = [ratio(px,g,0,0) for g in GROUPS]
    for stress in range(16):
        values = [*center,*bounds(px,stress)]
        yield [stress,f'{stress*500/277:.2f}',*[f'{float(x):.7f}' for x in values]]


def write(name,rows):
    with (HERE/name).open('w',newline='') as f:
        csv.writer(f,lineterminator='\n').writerows(rows)


if __name__=='__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--source',type=Path)
    args = ap.parse_args()
    if args.source:
        write('spectra.csv',extract(args.source))
    write('contrast.csv',table())
