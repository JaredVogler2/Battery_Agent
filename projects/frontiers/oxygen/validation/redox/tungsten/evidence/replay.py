"""Optional source replay with local pinned files. Pillow and PyMuPDF."""
import argparse
import io
from pathlib import Path
from fractions import Fraction
import re
from statistics import mean,median
import xml.etree.ElementTree as ET
from util import ROOT,rows,digest,check

YFIG='sciadv.aei9538-f1.webp'
YXML='PMC13715697.1.xml'
YSI='sciadv.aei9538_sm.pdf'
KSI='ja4c08115_si_001.pdf'
KXML='kong.xml'
CIFS=(*range(1514072,1514076),*range(1514008,1514015),4001896,2310515)


def native(doc,i):
    from PIL import Image
    ref,mask,*_=doc[i].get_images()[0]
    img=Image.open(io.BytesIO(doc.extract_image(ref)['image'])).convert('RGB')
    if mask:
        m=Image.open(io.BytesIO(doc.extract_image(mask)['image'])).convert('L')
        white=Image.new('RGB',img.size,'white')
        white.paste(img,mask=m)
        img=white
    return img


def lattices(cache):
    for n in CIFS:
        d=(cache/(str(n)+'.cif')).read_text()
        def field(k):
            hit=re.search(r'^_'+k+r'[ \t]+([^\n]+)',d,re.M)
            return hit.group(1).strip().strip("'") if hit else ''
        yield dict(cod=n,doi=field('journal_paper_doi'),formula=field('chemical_formula_sum'),
                   group=int(field('space_group_IT_number')),a=field('cell_length_a'),
                   c=field('cell_length_c'),Z=int(field('cell_formula_units_Z')))


def spinel_sites(cache):
    # Literal symmetry operations from each cubic CIF, with rational arithmetic.
    for cod in range(1514072,1514076):
        text=(cache/f'{cod}.cif').read_text()
        ops=re.findall(r"^\d+ '([-+xyz0-9/, ]+)'",text,re.M)
        if len(ops)!=192:
            raise ValueError('operation count')
        def value(s):
            return Fraction(s.split('(')[0])
        def transform(expr,incoming):
            m=re.fullmatch(r'(-?)([xyz])([+-][0-9]+/[0-9]+)?',expr.strip())
            sign,axis,shift=m.groups()
            return ((-1 if sign else 1)*incoming['xyz'.index(axis)]+Fraction(shift or 0))%1
        for atom,multi in [('Li1',8),('Mn1',16),('O1',32)]:
            row=next(s for s in text.splitlines() if s.startswith(atom+' ')).split()
            xyz=list(map(value,row[4:7]))
            sites={tuple(transform(c,xyz) for c in op.split(',')) for op in ops}
            if len(sites)!=multi:
                raise ValueError((atom,len(sites)))
            for x,y,z in sorted(sites):
                yield dict(cod=cod,site=atom,x=float(x),y=float(y),z=float(z),
                           occupancy=float(value(row[7])))


def kedge(ying,kong):
    y=ying.crop((1130,1040,1600,1510))
    for key,im,x0,x1,y0,y1 in [
        ('Y_LRMO',y,209,235,33,82),('Y_W',y,209,235,33,82),
        ('Y_MnIII',y,195,217,267,283),('Y_MnIV',y,217,243,213,236),
        ('K_LRMO',kong,319,340,24,139),('K_W',kong,319,340,80,139),
        ('K_LRMO_pre',kong,240,252,331,345),('K_W_pre',kong,240,252,321,335)]:
        for x in range(x0,x1+1):
            if key.startswith('Y') and 218<=x<=222 or key=='K_W' and 328<=x<=330:
                continue
            ys=[]
            for j in range(y0,y1+1):
                r,g,b=im.getpixel((x,j))
                if key=='Y_LRMO':
                    ok=b-r>40 and g<155
                elif key=='Y_W':
                    ok=r-b>38 and g<155
                elif key=='Y_MnIII':
                    ok=b-r>53 and g>145
                elif key=='Y_MnIV':
                    ok=b-r>46 and g<138
                elif key.startswith('K_W'):
                    ok=r-max(b,g)>80
                else:
                    ok=max(r,g,b)<148
                if ok:
                    ys.append(j)
            if ys:
                yield dict(key=key,x_px=x,y_px=float(median(ys)),n_px=len(ys))


def xrd(img):
    for x in range(194,724):
        sel={'Y_W':[],'Y_LRMO':[]}
        for y in range(70,560):
            if x>=415 and y<170:
                continue
            r,g,b=img.getpixel((x,y))
            if r-g>68 and r-b>68:
                sel['Y_W'].append(y)
            if b-r>125:
                sel['Y_LRMO'].append(y)
        for k,v in sel.items():
            if v:
                yield dict(key=k,x_px=x,y_px=float(median(v)),n_px=len(v))


def eds(y):
    # One projected particle. Regions chosen from the HAADF and O panels.
    # Coordinates in 195x196 panel tiles. No text or scale bar in any ROI.
    offsets={'W':(697,1051),'O':(893,1051),'Mn':(503,1251),'Ni':(697,1251),'Co':(893,1251)}
    colors={'W':(2,0),'O':(0,1),'Mn':(1,0),'Ni':(1,0),'Co':(0,2)}
    for elem,(x0,y0) in offsets.items():
        a,b=colors[elem]
        for dx in (-2,0,2):
            for dy in (-2,0,2):
                for name,x1,x2,j1,j2 in [('core',76,138,75,134),('top',70,138,4,21),
                                          ('rim',65,145,28,44),('outside',172,191,174,192)]:
                    vals=[]
                    for x in range(x1,x2+1):
                        for j in range(j1,j2+1):
                            px=y.getpixel((x+x0+dx,j+y0+dy))
                            vals.append(max(0,px[a]-px[b]))
                    yield dict(element=elem,x_shift=dx,y_shift=dy,area=name,n=len(vals),
                               contrast=mean(vals),fraction_gt40=sum(v>40 for v in vals)/len(vals),
                               fraction_gt70=sum(v>70 for v in vals)/len(vals))


def check_text(cache):
    y=' '.join(''.join(ET.parse(cache/YXML).getroot().itertext()).split())
    k=' '.join(''.join(ET.parse(cache/KXML).getroot().itertext()).split())
    for term in ('19.03°','(−1 1 2) reflection peak of spinel phase','6558.6 eV',
                 '6559.5 eV','Li32Mn15WO48','1.54178 Å','W6+ signals'):
        if term not in y:
            raise ValueError(term)
    if 'prepeaks of the Mn K-edge shift to the left' not in k:
        raise ValueError('Kong XAFS')


def sources(cache):
    import fitz
    from PIL import Image
    check_text(cache)
    img=Image.open(cache/YFIG).convert('RGB')
    with fitz.open(cache/YSI) as doc:
        for i,label in [(2,'Fig. S2.'),(3,'Fig. S3.'),(30,'14.2344'),(31,'0.0125')]:
            if label not in doc[i].get_text():
                raise ValueError('SI '+label)
        d=native(doc,3)
    with fitz.open(cache/KSI) as doc:
        if 'Figure S12.' not in doc[15].get_text():
            raise ValueError('Kong SI')
        k=native(doc,15)
    if [im.size for im in [img,d,k]]!=[(1600,1520),(902,691),(1270,829)]:
        raise ValueError('resolution')
    names=[YFIG,YXML,YSI,KXML,KSI,*[str(i)+'.cif' for i in CIFS]]
    pins=[dict(file=f,sha256=digest(cache/f)) for f in names]
    for f in ('../../wash_icp.csv','../1514066.cif'):
        pins.append(dict(file=f,sha256=digest(ROOT/f)))
    return {'sources.csv':rows(pins),'lattices.csv':rows(lattices(cache)),
            'sites.csv':rows(spinel_sites(cache)),
            'peak_points.csv':rows(kedge(img,k)),'S3_points.csv':rows(xrd(d)),
            'image_contrast.csv':rows(eds(img))}


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('cache',type=Path)
    parser.add_argument('--write',action='store_true')
    a=parser.parse_args()
    check(sources(a.cache),a.write)
