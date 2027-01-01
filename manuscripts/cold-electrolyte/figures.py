"""Draw the manuscript figures from numerical tables with embedded fonts."""
import csv
import os
from pathlib import Path

from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor

from grouping import PAIRS

BASE = Path(__file__).resolve().parent
FIG = BASE/'figures'
FIG.mkdir(exist_ok=True)
FONT = Path(os.environ.get('SANS_DIR', '/usr/share/fonts/truetype/liberation'))
for face, name in [('Regular', 'normal'), ('Bold', 'bold')]:
    pdfmetrics.registerFont(TTFont(name, str(FONT/f'LiberationSans-{face}.ttf')))

INK, MID, PALE = '#142F42', '#445969', '#D6DFE5'
A, B, TINT, GREEN = '#AE400E', '#006D6B', '#EEF5F5', '#C3E4DD'
BLUE, SHADE, BLUSH = '#275886', '#DFEAF4', '#FCF3EB'
W = 468


def read(file):
    with (BASE/file).open(newline='') as f:
        return list(csv.DictReader(f))


def start(stem, title, h):
    c = canvas.Canvas(str(FIG/(stem+'.pdf')), pagesize=(W, h), invariant=1, pageCompression=1,
                      initialFontName='normal')
    c.setAuthor('')
    c.setTitle(title)
    c.setLineCap(1)
    return c


def txt(c, x, y, value, size=9, color=INK, bold=False, anchor='l'):
    c.setFillColor(HexColor(color))
    c.setFont('bold' if bold else 'normal', size)
    draw = {'l': c.drawString, 'r': c.drawRightString, 'c': c.drawCentredString}[anchor]
    draw(x, y, str(value))


def line(c, x1, y1, x2, y2, color=PALE, width=.55, dash=()):
    c.setStrokeColor(HexColor(color))
    c.setLineWidth(width)
    c.setDash(dash)
    c.line(x1, y1, x2, y2)
    c.setDash([])


def band(c, x, y, w, h, fill):
    c.setFillColor(HexColor(fill))
    c.rect(x, y, w, h, stroke=0, fill=1)


def point(c, x, y, color, r=2.35):
    c.setFillColor(HexColor(color))
    if color == B:
        c.rect(x-r*.88, y-r*.88, r*1.76, r*1.76, fill=1, stroke=0)
    else:
        c.circle(x, y, r, stroke=0, fill=1)


def swarm(c, positions, y, color, r=2.):
    """Move near-coincident readings vertically, preserving every x coordinate."""
    placed = []
    for x in sorted(positions):
        for dy in [0, 1, -1, 2, -2, 3, -3, 4, -4]:
            offset = dy*(2*r+.5)
            if all(abs(old-x) > 2*r+.45 or old_y != offset for old, old_y in placed):
                placed.append((x, offset))
                break
        else:
            raise ValueError('Unresolved point collision')
    center = (min(z[1] for z in placed)+max(z[1] for z in placed))/2
    for x, offset in placed:
        point(c, x, y+offset-center, color, r)
    return max(z[1] for z in placed)-center+r


def readings():
    c = start('readings', 'All 62 conductivity readings and the original fits', 310)
    raw = read('focal.csv')
    fits = {r['recipe']: float(r['predicted']) for r in read('ranking.csv')}
    point(c, 6, 302, A, 3)
    txt(c, 14, 299, 'A   70 / 0 / 30', 9.5, A, True)
    point(c, 100, 302, B, 3)
    txt(c, 108, 299, 'B   63 / 7 / 30', 9.5, B, True)
    txt(c, 187, 299, 'EC / PC / EMC by solvent mass (%)', 9, MID)
    line(c, 366, 297, 366, 307, INK, 1.5)
    txt(c, 375, 299, 'Original fit (D1)', 9.5, INK)
    x = lambda v: 69 + (v-.4)/2.25*342
    band(c, 69, 35, x(1.25)-69, 232, BLUSH)
    txt(c, 3, 276, 'LiFSI', 9, MID, True)
    txt(c, 37, 276, 'Mix', 9, MID, True)
    txt(c, x(1.25), 276, '1.25 cutoff', 9, A, True, 'c')
    txt(c, 445, 276, 'Low / n', 9, MID, True, 'c')
    for v in [.5, .75, 1, 1.25, 1.5, 1.75, 2, 2.25, 2.5]:
        line(c, x(v), 35, x(v), 267, A if v == 1.25 else PALE,
             .9 if v == 1.25 else .5, [2, 2] if v == 1.25 else [])
        txt(c, x(v), 21, f'{v:g}', 9, A if v == 1.25 else MID, v == 1.25, 'c')
    for i, (share, a, na, b, nb) in enumerate(PAIRS):
        top = 267-i*46.4
        line(c, 2, top, W-2, top)
        txt(c, 17, top-26, f'{share}%', 9.5, INK, True, 'c')
        for j, (key, n, tag, col) in enumerate([(a, na, 'A', A), (b, nb, 'B', B)]):
            y = top-12.5-j*21.4
            vals = [float(r['k_mS_cm']) for r in raw if r['recipe'] == key]
            if len(vals) != n:
                raise ValueError(key)
            txt(c, 45, y-3, tag, 9.5, col, True, 'c')
            txt(c, 445, y-3, f'{sum(v < 1.25 for v in vals)} / {n}', 9.5, col, True, 'c')
            # Use a separate mark above nearby points so that no point is covered.
            spread = swarm(c, [x(v) for v in vals], y, col, 1.9)
            if spread > 11.8:
                raise ValueError((key, spread))
            xpos = x(fits[key])
            if min(abs(x(v)-xpos) for v in vals) < 4:
                line(c, xpos, y+spread+1.2, xpos, min(top-1, y+spread+5.2), INK, 1.45)
            else:
                line(c, xpos, y-5.0, xpos, y+5.0, INK, 1.45)
    line(c, 2, 35, W-2, 35)
    txt(c, 239, 3, 'Conductivity at −20 °C (mS/cm)', 10, INK, True, 'c')
    c.save()


def reversal():
    c = start('reversal', 'Selection, exclusion and the rank reversal at 50 mol% LiFSI', 225)
    foc = {r['reading_id']:float(r['k_mS_cm']) for r in read('focal.csv') if r['recipe']=='Y053'}
    d, = [r for r in read('d3.csv') if r['recipe']=='Y053' and r['temperature_C']=='-20']
    selected = d['reduced_traces'].split()
    kept = [v for v in selected if v not in d['peer_exclusions'].split()]
    if d['final_traces'] or len(kept)!=2:
        raise ValueError('Unexpected survivors')
    txt(c, 2, 212, 'a    Direct readings for A', 11, INK, True)
    txt(c, 244, 212, 'b    Fitted conductivity for A and B', 11, INK, True)
    line(c, 231, 4, 231, 197)
    def x(v, left):
        return left + (v-.5)*101
    for left in [8, 250]:
        for v in [.5, 1, 1.5, 2, 2.5]:
            line(c, x(v, left), 36, x(v,left), 180)
            txt(c, x(v,left), 23, f'{v:g}', 8.6, MID, False, 'c')
        txt(c, left+101, 5, 'Conductivity at −20 °C (mS/cm)', 9, INK, True, 'c')
    for i, (label, ids) in enumerate([('All six readings', list(foc)),
                                      ('Three selected', selected),
                                      ('Two pass the peer check', kept),
                                      ('None pass both checks', [])]):
        y = 169-40*i
        line(c, 8, y, 210, y)
        txt(c, 3, y+13, label, 9.3, INK if ids else A, True)
        if ids:
            swarm(c, [x(foc[k], 8) for k in ids], y, A, 2.45)
        else:
            band(c, 60, y-6, 98, 13, BLUSH)
            txt(c, 109, y-3, 'No direct observation', 8.6, A, False, 'c')
    rows = {(r['recipe'],r['scheme']):float(r['predicted_minus20_mS_cm']) for r in read('schemes.csv')}
    for i, (name, label) in enumerate([('D1','Original'), ('D2','Reduced'), ('D3','Filtered')]):
        y = 167-54*i
        xa, xb = (rows[k,name] for k in ('Y053','Y058'))
        txt(c, 246, y+16, f'{name}   {label}', 9.4, INK, True)
        line(c, x(xa,250), y, x(xb,250), y, MID, 1.)
        for tag, val, color in [('A',xa,A), ('B',xb,B)]:
            point(c, x(val,250), y, color, 3.2)
            sign = -1 if (val == min(xa,xb)) else 1
            # Separate labels across the common axis for the closest pair.
            txt(c, min(x(val,250)+sign*7, 466), y-13, f'{tag} {val:.3f}', 9, color, True,
                'r' if (sign == -1 or i==2) else 'l')
    txt(c, 246, 56, 'A extrapolated', 8.8, A)
    c.save()


def thresholds():
    c = start('thresholds', 'Low fractions under unknown grouping of readings', 215)
    r = read('thresholds.csv')
    x = lambda v: 43+(v-.50)*198
    y = lambda v: 83+108*v
    txt(c, 4, 204, 'A minus B, percentage points', 10, INK, True)
    band(c, 171, 203, 11, 8, GREEN)
    txt(c, 187, 203, 'All hierarchies', 9.2, MID)
    line(c, 262, 207, 275, 207, B, 1.35)
    txt(c, 280, 203, 'One layer', 9.2, MID)
    line(c, 343, 207, 356, 207, INK, 1.8)
    txt(c, 361, 203, 'Equal readings', 9.2, MID)
    cols = ('tree_min', 'tree_max', 'one_min', 'one_max', 'direct')
    intervals = [(x(float(d['left_excluded'] or .5)), x(float(d['right_included'] or 2.57)),
                  {k:y(float(d[k])) for k in cols}) for d in r]
    for lo, hi, vals in intervals:
        band(c, lo, vals['tree_min'], hi-lo, vals['tree_max']-vals['tree_min'], GREEN)
    for v in [-.5,-.25,0,.25,.5,.75,1]:
        line(c, x(.5), y(v), x(2.57), y(v), MID if v==0 else PALE, .85 if v==0 else .45)
        txt(c, 34, y(v)-3, f'{100*v:.0f}'.replace('-', '−'), 9.3, MID, False, 'r')
    for k in ('one_min','one_max','direct'):
        prev = None
        for lo, hi, vals in intervals:
            col, width = (INK, 1.65) if k=='direct' else (B, 1.1)
            if prev is not None:
                line(c, lo, prev, lo, vals[k], col, width)
            line(c, lo, vals[k], hi, vals[k], col, width)
            prev = vals[k]
    for v in [.5,.75,1,1.25,1.5,1.75,2,2.25,2.5]:
        txt(c, x(v), 15, f'{v:g}', 9.3, A if v==1.25 else MID, v==1.25, 'c')
    line(c, x(1.25), 25, x(1.25), 190, A, .9, (2, 2))
    for value in (.55, .16333333333, .05625):
        point(c, x(1.25), y(value), A, 2.15)
    txt(c, x(1.25)+6, y(.55)+4, '55.0', 8.5, INK, True)
    txt(c, x(1.25)+6, y(.16333)+4, '16.3', 8.5, B, True)
    txt(c, x(1.25)+6, y(.05625)+1.3, '5.6', 8.5, INK, True)
    txt(c, 247, 1, 'Low-reading cutoff at −20 °C (mS/cm)', 9.7, INK, True, 'c')
    c.save()


def sensitivity():
    c = start('sensitivity', 'Effect of retained readings by setpoint', 190)
    txt(c, 1, 179, 'a    Which exclusions change the ranking?', 10.6, INK, True)
    txt(c, 257, 179, 'b    Which three readings enter?', 10.6, INK, True)
    txt(c, 1, 159, 'A minus B, fitted mS/cm at −20 °C', 9.2, MID)
    txt(c, 257, 159, 'A minus B, fitted mS/cm at −20 °C', 9.2, MID)
    txt(c, 1, 136, 'A retained', 8.6, MID, True)
    txt(c, 1, 125, 'at −20 °C', 8.6, MID, True)
    txt(c, 113, 138, '3 at −10 °C', 8.7, MID, True, 'c')
    txt(c, 196, 138, '2 at −10 °C', 8.7, MID, True, 'c')
    for j, label in enumerate(['3', '2', '3', '2']):
        txt(c, 93+j*41, 124, label+' at 0 °C', 8.1, MID, False, 'c')
    for i,n in enumerate((3,2,0)):
        txt(c, 29, 96-i*29, n, 10, INK, True, 'c')
    for row in read('factorial.csv'):
        i = (3,2,0).index(int(row['n_A_minus20']))
        j = 2*(3-int(row['n_A_minus10']))+3-int(row['n_A_zero'])
        x, y = 93+j*41, 99-i*29
        higher = row['higher']=='Y053'
        band(c, x-20, y-13.8, 40, 27.6, BLUSH if higher else TINT)
        val = f"{float(row['A_minus_B']):+.3f}".replace('-', '−')
        txt(c, x, y-3, val, 9.2, A if higher else B, True, 'c')
    line(c, 245, 3, 245, 146)
    txt(c, 1, 8, 'Positive favors A', 9, A, True)
    txt(c, 103, 8, 'Negative favors B', 9, B, True)
    # Show exact finite ranges and counts without treating orderings as replicates.
    rows = read('triples.csv')
    x = lambda v: 287+73*(v+1.5)
    for v in [-1.5, -1, -.5, 0, .5]:
        line(c, x(v), 38, x(v), 134, MID if v==0 else PALE)
        txt(c, x(v), 26, f'{v:g}'.replace('-','−'), 8.4, MID, False, 'c')
    txt(c, 257, 139, 'High', 8.3, MID, True)
    txt(c, 450, 139, 'n', 8.3, MID, True, 'c')
    for high in range(4):
        y = 118-23*high
        gap = [float(r['Y053_fit_mS_cm'])-float(r['Y058_fit_mS_cm'])
               for r in rows if int(r['Y053_high_selected'])==high]
        color = A if min(gap)>0 else B
        txt(c, 266, y-3, high, 9, INK, True, 'c')
        txt(c, 450, y-3, len(gap), 9, INK, False, 'c')
        line(c, x(min(gap)), y, x(max(gap)), y, color, 2)
        for u in (min(gap), max(gap)):
            line(c, x(u), y-3, x(u), y+3, color, 1.)
    txt(c, 257, 8, 'Range across ordered selections', 9, MID, True)
    c.save()


if __name__ == '__main__':
    readings()
    reversal()
    thresholds()
    sensitivity()
