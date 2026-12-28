"""Replay Hartmann, Oswald and Diehl measurements from local sources.

python3 -B fraction_sources.py /path/to/cache [--write]
Inputs are st.pdf (IOP), owcam2.pdf (Cambridge), diehl.xml (PMC). No source is downloaded.
"""
import csv
from hashlib import sha256
from io import BytesIO, StringIO
from pathlib import Path
from unicodedata import normalize

ROOT = Path(__file__).resolve().parent
# Use page content rather than the download-specific Hartmann cover.
HARTMANN = 'e6150a74ea473466f213ccadb9056a1472ae5cd028e1060886e0777f4370ef4c'
IMAGES = {11:'5b8e4e8bad1795ef5f6968e39f01c52c5feaae82407cac3db602e5e500bf6d88',
          12:'5a795c3c1464f9c6f1042582cb41ff110291cbeada016d84a5f004c2362f1e22'}
DIEHL = 'f09fbe445befca4e1881bc6cffe01a724347998f58bd6464118fa1439fbce424'
OSWALD = '0e2b76c09c2ea0090816381c660b28b080735259e85bcbfc5fba734ac4e41eec'


def read(name):
    with (ROOT/name).open() as f:
        return list(csv.DictReader(f))


def serialize(rows):
    rows = list(rows)
    s = StringIO()
    writer = csv.DictWriter(s, list(rows[0]), lineterminator='\n')
    writer.writeheader()
    for r in rows:
        writer.writerow({k: f'{v:.8f}' if isinstance(v, float) else v for k, v in r.items()})
    return s.getvalue()


def verify(test, label):
    if not test:
        raise ValueError('Check source or extraction of '+label)


def compact(s):
    return ''.join(normalize('NFKC', s).split())


def verify_tables(h, o):
    for line in read('hartmann.csv'):
        if line['source'] == 'VI':
            trio = [line[k] for k in line if 'mAhg' in k]
            verify(''.join(trio) in h[11], str(trio))
        else:
            for k, label in zip(('Li','Ni','Co','Mn'), ('lithium','nickel','cobalt','manganese')):
                row = label+line[k+'_mgL']
                verify(row in h[5 if line['source']=='IV' else 7], row)
    for r in read('oswald.csv'):
        t = int(r['min'])
        row = (str(t)+'min' if t < 60 else str(t//60)+'h')+'-'+r['mass_ratio']+':1'
        row += r['LiOH_mM']+r['H_T1_molpct']
        verify(row in o[3], row)
    for line in read('protons.csv'):
        k = line['H_T2_molpct']+'±'+line['H_error_molpct']
        row = (str(int(line['min'])//60)+'h-'+line['mass_ratio']+':1'+
               ('-80°C' if line['temp_C']=='80' else '')+'-['+line['dry_C']+'°C]')
        verify(any(k in r[:36].replace('\x04','±') for r in o[5].split(row)[1:]), row)
    for col in ('H_T6_TGA_pct','H_T6_titration_pct'):
        target = ''.join(r[col] for r in read('protons.csv'))
        if col == 'H_T6_TGA_pct':
            target = '0.49'+target
        verify(any(target in p for p in o), target)


def minutes_and_lithium(h):
    # Fig. 2 vector centers, in PDF points in the upper left frame.
    for obj in h[6].get_drawings():
        r = obj['rect']
        if (obj['type']!='fs' or not (3.2<r.width<3.6 and 3.2<r.height<3.6)
                or obj['fill']!=(1.,1.,1.)):
            continue
        x,y = (r.x0+r.x1)/2, (r.y0+r.y1)/2
        if abs(x-112.64)<.2:  # legend
            continue
        c = obj['color']
        T = 90 if c[0]>.9 else 25 if c[1]>.4 else 70
        t = 1440 if x>250 else (x-67.903)*480/(219.012-67.903)
        # The first two plotted points precede the authors' stated minimum.
        if t < 4:
            continue
        yield dict(temp_C=T, x_pt=round(x,3), y_pt=round(y,3),
                   time_read_min=(round(t,2) if x<250 else 1440.),
                   nominal_min=round(t), Li_mM=round((240.903-y)*220/(240.903-70.492),3))


# Manual search windows in the original extracted bitmaps. These are centers
# within about four pixels, not the final measured values.
CYCLES = (8,10,12,14,17,18,20,100)
Y = {'post':(493,668,757,555,211,260,260,333),
     'none':(343,421,491,356,276,349,358,443),
     'received':(278,414,536,314,184,279,295,501),
     'thin':(159,241,314,178,94,168,175,271)}
DISCHARGE = (1,2,3,1,.1,1,1,1)


def center(mask, x, y):
    """Fit a 5.45 pixel radius color ring with a clear center to within 4 px."""
    import numpy as np
    x0, y0 = round(x), round(y)
    m = mask[y0-12:y0+13, x0-12:x0+13].astype(int)
    v,u = np.mgrid[-12:13,-12:13]
    best = None
    for a in range(-4,5):
        for b in range(-4,5):
            d = np.sqrt((v-b)**2+(u-a)**2)
            ann = np.exp(-0.5*((d-5.45)/1.2)**2)
            score = ((m*ann).sum()/ann.sum() - .5*m[d<3.5].mean()
                     - .004*((x0+a-x)**2+(y0+b-y)**2))
            best = max(best or (-999,0,0), (score,x0+a,y0+b))
    return best


def markers(h):
    from PIL import Image
    import numpy as np
    for i in (12,11):
        b = h.extract_image(h[i].get_images()[0][0])['image']
        verify(sha256(b).hexdigest() == IMAGES[i], 'Fig. '+str(i-4))
        r,g,z = np.array(Image.open(BytesIO(b)).convert('RGB'),dtype=int).transpose(2,0,1)
        masks = ({'post': (g-r>40)&(g-z>15), 'none': (z-r>55)&(z-g>20),
                  'received': np.maximum.reduce((r,g,z))<100}
                 if i==12 else {'thin': (r-z>60)&(g-z>60)})
        for group,mask in masks.items():
            for n,y,c in zip(CYCLES,Y[group],DISCHARGE):
                x = 109+14.74*n if n<18 else 374.8+6.34*(n-18)
                score,a,b = center(mask,x,y)
                verify(score>.17, 'ring '+str((group,n,x,y,score,a,b)))
                q = 275-(b-14.5)*175/((774 if i==12 else 773)-14.5)
                yield dict(fig=i-4,series=group,cycle=n,rate_C=c,x_px=a,y_px=b,
                           fit_score=round(float(score),3),q_mAhg=round(float(q),2))


def verify_diehl(path):
    import xml.etree.ElementTree as ET
    verify(sha256(path.read_bytes()).hexdigest()==DIEHL, 'Diehl XML')
    d=ET.parse(path)
    t=[compact(''.join(o.itertext())) for o in d.findall('.//table-wrap')]
    for line in read('diehl.csv'):
        mid='%' if line['table']=='1' else ''
        token=line['Li6_pct']+mid+'±'+line['reported_pm_pct']
        verify(token in t[int(line['table'])-1],token)
    verify('95%+(1−x)×7.59%' in compact(''.join(d.getroot().itertext())), 'Li6 mixing')
    verify('1form0.410.590.270.730.480.52' in t[2],'point fraction')


def replay(cache, write=False):
    import fitz
    p = Path(cache)
    verify_diehl(p/'diehl.xml')
    verify(sha256((p/'owcam2.pdf').read_bytes()).hexdigest() == OSWALD, 'Oswald binary')
    with fitz.open(p/'st.pdf') as h, fitz.open(p/'owcam2.pdf') as o:
        ht = [compact(pg.get_text()) for pg in h]
        verify(sha256(''.join(ht[1:]).encode()).hexdigest()==HARTMANN, 'Hartmann text')
        verify_tables(ht, [compact(pg.get_text()) for pg in o])
        for name, values in (('hartmann_kinetics.csv', minutes_and_lithium(h)),
                             ('hartmann_graphite.csv', markers(h))):
            data = serialize(values)
            if write:
                (ROOT/name).write_text(data)
            else:
                verify((ROOT/name).read_text()==data,name)


if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('cache')
    ap.add_argument('--write',action='store_true')
    args = ap.parse_args()
    replay(args.cache,args.write)
    print('Source checks passed')
