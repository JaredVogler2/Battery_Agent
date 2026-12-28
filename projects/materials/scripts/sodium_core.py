"""M06. Conditional core-energy and charge accounting for Zhang et al. 2023."""
import argparse
import csv
from fractions import Fraction as Q
import hashlib
import io
from pathlib import Path
from statistics import median

OUT = Path(__file__).resolve().parents[1]/'results'
HASH = '0c03eba78dcb4662194178a1abf1d48210636bd6718b953c8375baadb5a14bf9'
F = Q('96485.33212')/3600  # Ah per mole of electrons
NA, H, C, O = map(Q, ('22.98977','1.008','12.011','15.999'))
ACID = 2*C+4*H+2*O
AREA = Q('8.5')*13*6*2  # gross positive coating, cm²
LOAD = Q('.015')  # nominal g per cm² per face
AC = Q('.02')
ACTIVE = Q('.942')
# Truncate at three readable digits, two before the decimal point.
SCALES = (Q('55.2'), Q('54.0'))
TOPS = (119,229,311,420,502,582)  # first red pixel near each bar center, SI Fig. S2


def scale_readout(image):
    """First three digits of each seven-segment display in the SI p. 24 JPEG."""
    def signal(x,y):
        r,_,b = image.getpixel((x,y))
        return b-r

    def digit(cx):
        # Median peak blue contrast along the middle of each segment.
        values = [median(max(signal(x,y) for y in range(cy-3,cy+4))
                         for x in range(cx-5,cx+6)) for cy in (383,405,426)]
        values.extend(median(max(signal(x,y) for x in range(cx+dx-3,cx+dx+4))
                             for y in range(cy-5,cy+6))
                      for cy in (394,416) for dx in (-9,9))
        if any(35 < v < 65 for v in values):
            raise ValueError('unclear segment')
        # Top, middle, bottom, upper left/right, lower left/right.
        masks = ('1011111','0000101','1110110','1110101','0101101',
                 '1111001','1111011','1000101','1111111','1111101')
        return str(masks.index(''.join('1' if v>=65 else '0' for v in values)))

    centers = ((115,145,174), (518,545,572))
    return tuple(Q(int(''.join(map(digit,group))),10) for group in centers)


def replay(pdf):
    raw = pdf.read_bytes()
    if len(raw) != 9839091 or hashlib.sha256(raw).hexdigest() != HASH:
        raise ValueError('expected ACS Figshare file 42813119')
    from PIL import Image
    from pypdf import PdfReader
    reader = PdfReader(io.BytesIO(raw))

    def picture(page, size):
        obj, = reader.pages[page-1]['/Resources']['/XObject'].values()
        image = Image.open(io.BytesIO(obj.get_object().get_data())).convert('RGB')
        if image.size != size:
            raise ValueError('image dimensions changed')
        return image

    if scale_readout(picture(24,(778,442))) != SCALES:
        raise ValueError('balance displays changed')
    im = picture(5,(1299,847))
    def red(x,y):
        r,_,b = im.getpixel((x,y))
        return r-b > 40
    tops = tuple(next(y for y in range(65,773) if red(x,y))
                 for x in (299,447,595,743,891,1039))
    lines = [y for y in range(im.height)
             if sum(max(im.getpixel((x,y))) < 45 for x in range(im.width)) > 800]
    if tops != TOPS or lines != [61,62,63,64,773,774,775,776]:
        raise ValueError('Fig. S2 geometry changed')


def bars():
    for i,top in enumerate(TOPS):
        yield dict(AC_label_percent=i, top_row=top,
                   residual_Na_ppm=(Q('774.5')-top)*30000/712,
                   decrease_vs_untreated_ppm=Q((top-TOPS[0])*30000,712))


def inputs(active_loading):
    # Two interpretations of the same printed 15 mg/cm².
    coat = AREA*LOAD/(ACTIVE if active_loading else 1)
    acid = coat*AC
    return dict(positive_coating_g=coat, acid_equivalent_g=acid,
                nominal_oxide_g=coat*ACTIVE, sodium_equivalent_g=acid*NA/ACID,
                maximum_Ah=acid*F/ACID, at_half_cell_yield_Ah=acid*(ACID-H+NA)/ACID*Q('.300'))


def scenario(active_loading, e0, e1, m0, m1):
    """Conditional on the scale photos supplying the two core denominators."""
    if min(e0,e1,m0,m1)<=0 or e1*m1 <= e0*m0:
        raise ValueError('expected positive quantities with an energy increase')
    d = inputs(active_loading)
    w0,w1 = m0*e0/1000,m1*e1/1000
    gain = w1-w0
    q = d['maximum_Ah']
    return dict(loading_basis='oxide' if active_loading else 'coating', **d,
                untreated_g=m0, treated_g=m1, untreated_Wh_kg=e0, treated_Wh_kg=e1,
                untreated_Wh=w0, treated_Wh=w1, gain_Wh=gain,
                fraction_gain=gain/w0, minimum_extra_mean_V=gain/q,
                excess_at_4p3_Wh=gain-Q('4.3')*q,
                minimum_acid_at_4p3_g=gain*ACID/(F*Q('4.3')),
                max_treated_Ah_same_mean_or_lower=w1*q/gain)


def scenarios():
    left,right = SCALES
    width = Q('.1')
    for active in (False,True):
        for r in (Q(0),Q('.5')):
            # Favorable means the smallest absolute gain to be explained.
            for label,u in (('favorable',1),('adverse',-1)):
                m0 = left+(width if u==1 else 0)
                m1 = right+(width if u==-1 else 0)
                result = scenario(active,Q(112)+u*r,Q(130)-u*r,m0,m1)
                yield dict(corner=label, density_allowance_Wh_kg=r, **result)


def check(write=False):
    for name,rows in [('budget',list(scenarios())),('alkali',list(bars()))]:
        buf = io.StringIO()
        writer = csv.writer(buf,lineterminator='\n')
        writer.writerow(rows[0])
        for row in rows:
            writer.writerow(f'{float(x):.9f}' if isinstance(x,Q) else x
                            for x in row.values())
        p = OUT/f'core_{name}.csv'
        if write:
            p.write_text(buf.getvalue(),encoding='utf8')
        elif p.read_text(encoding='utf8') != buf.getvalue():
            raise ValueError('stale table '+p.name)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pdf',type=Path,help='optional SI verification with pypdf and Pillow')
    parser.add_argument('--write',action='store_true')
    args = parser.parse_args()
    if args.pdf:
        replay(args.pdf)
        print('Verified Zhang et al. supplement, scales and bar locations.')
    check(args.write)
    print('Checked core-energy scenarios and residual-sodium chart readings.')
