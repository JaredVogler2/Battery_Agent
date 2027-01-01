"""The same vector geometry drives the public SVGs and the illustrated brief."""
import argparse
from html import escape
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
COLD = HERE.parent/'cold-electrolyte'
FLOW = HERE.parent/'flow-inventory'
sys.path[:0] = [str(COLD), str(FLOW)]
import controls
import reversal
from fixture import PILOT, range_row
from dataclasses import replace
import study

INK = '#122D45'
MUTED = '#435D70'
GRID = '#D7E2E8'
TEAL = '#006F68'
RUST = '#A54716'
SOFT = '#E0F4EC'
PALE = '#FCF1E8'
WHITE = '#FFFFFF'


class Scene:
    def __init__(self, w, h, title, description):
        self.w, self.h = w, h
        self.title, self.description = title, description
        self.items = []
        self.rect(0, 0, w, h, WHITE)

    def rect(self, x, y, w, h, color):
        self.items.append(('rect', (x, y, w, h, color)))

    def line(self, x, y, x2, y2, color=GRID, width=1.5, dash=0):
        self.items.append(('line', (x, y, x2, y2, color, width, dash)))

    def text(self, x, y, message, size=18, color=INK, bold=False, anchor='start'):
        self.items.append(('text', (x, y, message, size, color, bold, anchor)))

    def dot(self, x, y, symbol, color, size=5.3):
        self.items.append(('dot', (x, y, symbol, color, size)))

    def svg(self):
        lines = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
                 f'viewBox="0 0 {self.w} {self.h}" role="img" aria-labelledby="title description">',
                 f'<title id="title">{escape(self.title)}</title>',
                 f'<desc id="description">{escape(self.description)}</desc>',
                 '<g font-family="Liberation Sans,Arial,sans-serif">']
        for method, args in self.items:
            if method == 'rect':
                x, y, w, h, color = args
                tag = f'rect x="{x:.3f}" y="{y:.3f}" width="{w:.3f}" height="{h:.3f}" fill="{color}"'
            elif method == 'line':
                x, y, u, v, c, w, dash = args
                tag = (f'line x1="{x:.3f}" y1="{y:.3f}" x2="{u:.3f}" y2="{v:.3f}" '
                       f'stroke="{c}" stroke-width="{w}"')
                if dash:
                    tag += f' stroke-dasharray="{dash} {dash}"'
            elif method == 'text':
                x, y, msg, size, color, bold, align = args
                lines.append(f'<text x="{x:.3f}" y="{y:.3f}" font-size="{size}" fill="{color}" '
                             f'font-weight="{700 if bold else 400}" text-anchor="{align}">{escape(msg)}</text>')
                continue
            elif method == 'dot':
                x, y, sym, c, r = args
                if sym == 'circle':
                    tag = f'circle cx="{x:.3f}" cy="{y:.3f}" r="{r}" fill="{c}" stroke="white"'
                elif sym == 'square':
                    tag = (f'rect x="{x-r:.3f}" y="{y-r:.3f}" width="{2*r}" height="{2*r}" '
                           f'fill="{c}" stroke="white"')
                else:
                    tag = (f'path d="M{x:.3f},{y-r:.3f} l{r},{r} l-{r},{r} l-{r},-{r} z" '
                           f'fill="white" stroke="{c}" stroke-width="2.5"')
            lines.append('<'+tag+'/>')
        return '\n'.join(lines+['</g>', '</svg>', ''])

    def pdf(self, page, left, top, width):
        """Draw using the report's registered sans-serif fonts."""
        from reportlab.lib.colors import HexColor
        page.saveState()
        page.translate(left, top)
        page.scale(width/self.w, width/self.w)
        for method, args in self.items:
            if method == 'rect':
                x, y, w, h, c = args
                page.setFillColor(HexColor(c))
                page.rect(x, -y-h, w, h, fill=1, stroke=0)
            elif method == 'line':
                x, y, u, v, c, w, dash = args
                page.setStrokeColor(HexColor(c))
                page.setLineWidth(w)
                page.setDash([dash, dash] if dash else [])
                page.line(x, -y, u, -v)
                page.setDash([])
            elif method == 'text':
                x, y, s, size, c, bold, anchor = args
                page.setFillColor(HexColor(c))
                page.setFont('SansB' if bold else 'Sans', size)
                fn = {'middle': page.drawCentredString, 'start': page.drawString, 'end': page.drawRightString}
                fn[anchor](x, -y, s)
            else:
                x, y, sym, c, r = args
                page.setFillColor(HexColor(c))
                page.setStrokeColor(HexColor(WHITE))
                page.setLineWidth(1)
                if sym == 'circle':
                    page.circle(x, -y, r, fill=1, stroke=1)
                elif sym == 'square':
                    page.rect(x-r, -y-r, 2*r, 2*r, fill=1, stroke=1)
                else:
                    page.setFillColor(HexColor(WHITE))
                    page.setStrokeColor(HexColor(c))
                    page.setLineWidth(2.5)
                    path = page.beginPath()
                    path.moveTo(x, -y+r)
                    for dx, dy in [(r, 0), (0, -r), (-r, 0)]:
                        path.lineTo(x+dx, -y+dy)
                    path.close()
                    page.drawPath(path, fill=1, stroke=1)
        page.restoreState()


def stack(values, scale, sep):
    """Keep x exact. Pack overlapping points in a centered vertical stack."""
    positions = sorted(scale(v) for v in values)
    clusters = []
    for x in positions:
        if not clusters or x - clusters[-1][-1] > sep:
            clusters.append([])
        clusters[-1].append(x)
    for group in clusters:
        for i, x in enumerate(group):
            yield x, (i-(len(group)-1)/2)*sep


def cold():
    s = Scene(1060, 645, 'Conductivity at -20 °C by salt composition',
              '62 individual readings. The five original mixtures show two clusters. '
              'Their fitted values lie in the gaps. Only one substituted observation is low.')
    arms = study.recipes(study.load()['Y'])
    fits = {f['recipe']: f for f in study.match_fits(study.load()['Y'])}
    scale = lambda k: 140+(k-.45)/2.15*738
    s.dot(31, 27, 'circle', RUST, 8)
    s.text(49, 34, 'Original', 20, RUST, True)
    s.dot(174, 27, 'square', TEAL, 7)
    s.text(191, 34, '7% PC', 20, TEAL, True)
    s.dot(313, 27, 'diamond', INK, 8)
    s.text(334, 34, 'Original fitted curve', 20)
    s.rect(590, 17, 28, 20, PALE)
    s.text(627, 34, 'Below 1.25 mS/cm', 20)
    s.text(65, 78, 'LiFSI', 18, MUTED, True, 'middle')
    s.text(506, 78, 'Ionic conductivity at -20 °C  (mS/cm)', 20, INK, True, 'middle')
    s.text(973, 78, 'Low / total', 18, MUTED, True, 'middle')
    s.rect(140, 97, scale(1.25)-140, 475, PALE)
    for y in range(97, 573, 95):
        s.line(20, y, 1040, y)
    for t in (.5, 1, 1.5, 2, 2.5):
        x = scale(t)
        s.line(x, 97, x, 572)
        s.text(x, 600, f'{t:.1f}', 19, MUTED, False, 'middle')
    x = scale(1.25)
    s.line(x, 97, x, 572, RUST, 1.6, 5)
    s.text(x, 600, '1.25', 19, RUST, True, 'middle')
    for i, salt in enumerate(study.SALTS):
        y = 144.5+95*i
        s.text(65, y+7, f'{salt}%', 24, INK, True, 'middle')
        for pc, pos, sym, clr in ((0, y-21, 'circle', RUST), (7, y+21, 'square', TEAL)):
            z = arms[salt, pc]
            for xx, dy in stack([v.k[-20] for v in z], scale, 8):
                s.dot(xx, pos+dy, sym, clr, 4.6)
            if pc == 0:
                s.dot(scale(fits[z[0].recipe]['prediction']), pos, 'diamond', INK, 8)
            s.text(970, pos+7, f'{sum(v.low for v in z)} / {len(z)}', 21, clr, True, 'middle')
    s.text(20, 633, 'LiFSI is a molar share of the salts. PC is a mass share of the solvents. Each symbol is one reading or fit.', 17, MUTED)
    return s


def flow():
    s = Scene(1060, 570, 'Theoretical limits on loaded capacity near the test volume',
              'At 52.5 mL, the lowest ceiling for equal 36.1% fills is 100.56 mAh. '
              'The highest for 50% is 99.50 mAh. No actual capacity is predicted.')
    lo, hi = controls.volume_window()
    X = lambda v: 89 + (v-50.5)*184
    Y = lambda q: 270-(q-100)*45
    s.line(27, 24, 61, 24, TEAL, 5)
    s.text(73, 31, '36.1% fill, lowest ceiling', 20, TEAL, True)
    s.line(367, 24, 401, 24, RUST, 5, 8)
    s.text(413, 31, '50% fill, highest ceiling', 20, RUST, True)
    s.rect(711, 14, 31, 21, SOFT)
    s.text(754, 31, 'Target separates the fills', 20)
    s.text(22, 74, 'Loaded capacity ceiling  (mAh)', 19, INK, True)
    s.rect(X(lo), 90, X(hi)-X(lo), 360, SOFT)
    for q in (96, 98, 100, 102, 104):
        s.text(68, Y(q)+6, str(q), 18, INK if q == 100 else MUTED, q == 100, 'end')
        s.line(89, Y(q), 825, Y(q), GRID)
    for v in (50.5, 51, 51.5, 52, 52.5, 53, 53.5, 54, 54.5):
        s.line(X(v), 450, X(v), 458, MUTED)
        s.text(X(v), 482, f'{v:g}', 18, MUTED, v == 52.5, 'middle')
    s.line(89, 270, 825, 270, INK, 2, 7)
    s.text(841, 277, '100 mAh target', 19, INK, True)
    s.line(X(52.5), 90, X(52.5), 450, MUTED, 1.5, 6)
    spec = replace(PILOT, x=.361)
    # Over the plotting interval both lines are affine. Check intermediate
    # points against the full inventory model to guard against new kinks.
    rows = [range_row(50.5 + i/10, .361, 1, spec) for i in range(41)]
    for key, color, dash, label, symbol in [
        ('min_loaded_ceiling', TEAL, 0, '36.1%', 'square'),
        ('high_50_bound', RUST, 10, '50%', 'circle')
    ]:
        y0, y1 = rows[0][key], rows[-1][key]
        for i, row in enumerate(rows):
            if abs(row[key]-y0-i*(y1-y0)/40) > 1e-7:
                raise ValueError('Nonlinear region in chart')
        s.line(X(50.5), Y(y0), X(54.5), Y(y1), color, 4.5, dash)
        s.text(841, Y(y1)+7, label, 20, color, True)
        x, y = X(52.5), Y(rows[20][key])
        s.dot(x, y, symbol, color, 7)
        if key == 'min_loaded_ceiling':
            s.text(x-12, y-15, f'{rows[20][key]:.2f}', 21, color, True, 'end')
        else:
            s.text(x+12, y+30, f'{rows[20][key]:.2f}', 21, color, True)
    s.text(457, 519, 'Nominal counter-loop volume  (mL)', 20, INK, True, 'middle')
    s.text(22, 555, 'Inventory model with 1 mAh extra drift. The shaded interval also preserves the liquid-only ceiling.', 18, MUTED)
    return s


def gradient():
    s = Scene(1060, 530, 'Checking the 100 mAh target before discharge',
              'At a 20 percentage point upper assay limit, the upper charge bound is 98.17 mAh '
              'for 55 mL and 96.33 for 52.5 mL. The curves cross 100 at 23.94 and 28.01 points.')
    X = lambda p: 86+(p-12)*31
    Y = lambda q: 221-(q-100)*23
    s.line(26, 23, 65, 23, TEAL, 5)
    s.text(79, 30, '55 mL, 6.6–93.4% limits', 20, TEAL, True)
    s.line(371, 23, 410, 23, RUST, 5, 8)
    s.text(426, 30, '52.5 mL, 5–95% limits', 20, RUST, True)
    s.rect(738, 12, 28, 21, PALE)
    s.text(777, 30, 'Below target', 20, INK)
    s.text(24, 62, 'Upper bound on discharge  (mAh)', 19, INK, True)
    s.rect(X(12), Y(100), X(36)-X(12), Y(92)-Y(100), PALE)
    for q in range(92, 107, 2):
        s.text(66, Y(q)+6, str(q), 18, INK if q == 100 else MUTED, q == 100, 'end')
        s.line(X(12), Y(q), X(36), Y(q), GRID)
    for p in range(12, 37, 4):
        s.line(X(p), Y(92), X(p), Y(92)+8, MUTED)
        s.text(X(p), 438, str(p), 19, MUTED, p == 20, 'middle')
    s.line(X(12), Y(100), X(36), Y(100), INK, 2, 6)
    s.text(844, Y(100)+7, '100 mAh target', 19, INK, True)
    s.line(X(20), Y(106), X(20), Y(92), MUTED, 1.5, 6)
    for (v, spec), color, sym, dash, dy in [
            (reversal.DESIGNS[1], TEAL, 'square', 0, -1),
            (reversal.DESIGNS[0], RUST, 'circle', 10, 1)]:
        z = [reversal.ceiling(v, spec, p/100) for p in range(12, 37)]
        if any(abs(q - z[0] - (z[-1]-z[0])*i/24) > 1e-7 for i, q in enumerate(z)):
            raise ValueError('Gradient curve changed shape')
        s.line(X(12), Y(z[0]), X(36), Y(z[-1]), color, 4.5, dash)
        s.text(845, Y(z[-1])+7, f'{v:g} mL', 20, color, True)
        s.dot(X(20), Y(z[8]), sym, color, 7)
        s.text(X(20)+dy*13, Y(z[8])+dy*16+6, f'{z[8]:.2f}', 20, color, True,
               'end' if dy < 0 else 'start')
        cross = 100*reversal.minimum_gradient(v, spec)['min_gradient']
        s.dot(X(cross), Y(100), sym, color, 7)
        s.text(X(cross)+dy*10, Y(100)+dy*23+6, f'{cross:.2f}', 20, color, True,
               'end' if dy < 0 else 'start')
    s.text(458, 474, 'Upper limit on working minus counter oxidation  (percentage points)',
           19, INK, True, 'middle')
    s.text(23, 513, 'Both loops start at 36.1% nominal oxidation. Include measurement error in the horizontal value.', 18, MUTED)
    return s


def verify(write=False):
    for path, scene in [(COLD/'splits.svg', cold()), (FLOW/'window.svg', flow()),
                        (FLOW/'gradient.svg', gradient())]:
        data = scene.svg().encode('utf-8')
        ET.fromstring(data)
        if write:
            path.write_bytes(data)
        if data != path.read_bytes():
            raise ValueError(f'Stale chart {path}')
        print(f'Checked {path.name}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    verify(parser.parse_args().write)
