"""Build the four-page illustrated brief with live links and vector graphics.

Python 3.11+, ReportLab and Liberation Sans/Serif. Pass --write to regenerate.
"""
from argparse import ArgumentParser
from io import BytesIO
import os
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import letter
from reportlab.lib.utils import simpleSplit
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

import charts
from charts import INK, MUTED, GRID, TEAL, RUST, SOFT, PALE

BASE = 'https://github.com/JaredVogler2/Battery_Agent/'
TRACK = BASE+'tree/main/projects/frontiers/'
PAGES = BASE+'blob/main/projects/frontiers/'
L, W, H = 45, letter[0]-90, letter[1]
DOI = 'https://doi.org/'
COLD, FLOW = 'cold-electrolyte/', 'flow-inventory/'


def width(msg, f, size):
    return pdfmetrics.stringWidth(msg, f, size)


class Brief:
    def __init__(self, stream):
        self.c = canvas.Canvas(stream, pagesize=letter, invariant=1, pageCompression=1,
                               lang='en-US', initialFontName='Sans')
        self.c.setTitle('Two battery experiments | Cold electrolytes and flow-cell inventory')
        self.c.setCreator('Battery Agent | projects/frontiers/advances/brief.py')
        self.c.setSubject('Reanalysis of lithium electrolyte data and a proposed symmetric flow test')
        self.c.setAuthor('Battery Agent research repository')
        self.page = 0

    def line(self, x, y, x2, y2, color=GRID, lw=.8):
        self.c.setStrokeColor(HexColor(color))
        self.c.setLineWidth(lw)
        self.c.line(x, H-y, x2, H-y2)

    def box(self, x, y, w, h, color):
        self.c.setFillColor(HexColor(color))
        self.c.rect(x, H-y-h, w, h, stroke=0, fill=1)

    def text(self, x, y, msg, size=11.3, font='Sans', color=INK, right=False):
        w = width(msg, font, size)
        if right:
            x -= w
        if x+w > L+W+.05 or x < L-.05 or y > H-14:
            raise ValueError((x, y, w, msg))
        self.c.setFillColor(HexColor(color))
        self.c.setFont(font, size)
        self.c.drawString(x, H-y, msg)
        return w

    def para(self, y, msg, x=L, w=W, size=11.3, leading=15.4, color=INK, limit=715):
        lines = simpleSplit(msg, 'Sans', size, w)
        for line in lines:
            self.text(x, y, line, size, color=color)
            y += leading
        if y-leading > limit:
            raise ValueError((lines[-1], y-leading, limit))
        return y

    def begin(self, code, title, subtitle):
        self.page += 1
        self.c.bookmarkPage(f'p{self.page}')
        self.c.addOutlineEntry(title, f'p{self.page}')
        self.box(L, 27, 4, 12, TEAL)
        self.text(L+11, 37, 'BATTERY AGENT     /     RESEARCH BRIEF', 9.3, 'SansB', TEAL)
        self.text(L+W, 37, code, 9.3, 'SansB', MUTED, True)
        self.line(L, 49, L+W, 49)
        self.text(L, 86, title, 29.5, 'SerifB')
        self.para(111, subtitle, size=12.5, leading=16, color=MUTED, limit=144)

    def head(self, y, msg):
        self.text(L, y, msg, 15.7, 'SerifB')

    def band(self, top, title, body, warn=False, height=78):
        clr = RUST if warn else TEAL
        self.box(L, top, W, height, PALE if warn else SOFT)
        self.box(L, top, 3, height, clr)
        self.text(L+14, top+20, title, 11.7, 'SansB', clr)
        self.para(top+38, body, L+14, W-29, size=10.9, leading=14.6, limit=top+height-8)

    def table(self, top, cols, rows, highlight=0):
        right = [L+x for x in cols]
        for i, row in enumerate(rows):
            y = top+i*28
            if i == 0:
                self.box(L, y, W, 28, INK)
            elif i == highlight:
                self.box(L, y, W, 28, SOFT)
            text = '#FFFFFF' if not i else (TEAL if i == highlight else INK)
            f = 'SansB' if i in (0, highlight) else 'Sans'
            end = L
            for j, (x, word) in enumerate(zip(right, row, strict=True)):
                size = 10.0 if i == 0 else 11.0
                start = x - (width(word, f, size) if j else 0)
                if start < end+6:
                    raise ValueError(('columns', row, j))
                end = start+self.text(x, y+18.3, word, size, f, text, bool(j))
            if i:
                self.line(L, y+28, L+W, y+28)

    def link(self, x, y, name, url):
        w = self.text(x, y, name, 9.25, 'SansB', TEAL)
        self.line(x, y+2.2, x+w, y+2.2, TEAL, .5)
        self.c.linkURL(url, (x-1, H-y-4, x+w+1, H-y+10), relative=0, thickness=0)
        return x+w+19

    def end(self, links):
        self.line(L, 725, L+W, 725)
        x = L
        for name, url in links:
            x = self.link(x, 744, name, url)
        self.text(L, 766, '1 JANUARY 2027     /     EXPLORATORY RESEARCH', 8.8, 'SansB', MUTED)
        self.text(L+W, 766, f'{self.page}   /   4', 9, 'SansB', MUTED, True)
        self.c.showPage()

    def electrolyte(self):
        self.begin('F21    /    ARCHIVED MEASUREMENTS',
                   'A cold split hidden by the average',
                   'At −20 °C, five lithium electrolyte recipes gave two very different sets of readings. '
                   'A smooth curve for each recipe landed in the empty space between them.')
        self.band(146, '21 of 36 low readings in the original liquid, 1 of 26 with 7% PC',
                  'At a fixed 30% ethyl methyl carbonate (EMC), replace seven percentage points of ethylene '
                  'carbonate (EC) with propylene carbonate (PC). The comparison spans five blends of LiFSI '
                  'and LiPF₆ salts near 0.9 mol per kilogram of solvent.')
        charts.cold().pdf(self.c, L-7, H-234, W+14)
        self.head(587, 'What changed in the archive?')
        self.para(606, 'Giving each salt blend equal weight, the mean rose from 1.435 to 2.147 mS/cm. '
                       'Among readings above the exploratory cutoff, it barely moved, from 2.219 to 2.194. '
                       'Fewer very low readings explain the apparent gain. The single low PC reading was '
                       'the worst of all 62.', limit=650)
        self.para(671, 'These are existing mixtures measured by Yan and colleagues and released by Fischer '
                       'and colleagues. Preparation IDs are missing. The original recipes precede the PC '
                       'variants in the file, so batch effects could explain part of the difference.',
                  color=MUTED)
        self.end([('Study and data', TRACK+COLD), ('Yan et al. · paper', DOI+'10.1039/D3TA06249J'),
                  ('Fischer et al. · data', DOI+'10.5281/zenodo.18429013'),
                  ('Attribution and license', TRACK+COLD+'data/')])

    def test(self):
        self.begin('F21    /    PROPOSED EXPERIMENT',
                   'Where does the substitution help?',
                   'The large change appeared only at the highest EC content tested in this comparison. '
                   'Start there if the application requires 30% EMC.')
        self.head(162, 'Replace one tenth of the original EC with PC')
        self.table(177, [10, 345, 510], [
            ['EC / PC / EMC by solvent weight (%)', 'Low at −20 °C', 'Mean change (mS/cm)'],
            ['70 / 0 / 30  →  63 / 7 / 30', '21/36  →  1/26', '+0.7122'],
            ['50 / 0 / 50  →  45 / 5 / 50', '0/27  →  0/27', '+0.0090'],
            ['30 / 0 / 70  →  27 / 3 / 70', '0/45  →  0/50', '+0.0023']], 1)
        self.para(308, 'Mean changes give each salt blend equal weight. The PC dose and salt loading vary across '
                       'rows. A lower-EC blend may already outperform the candidate in the cold when more EMC is allowed.',
                  size=10.5, leading=14, color=MUTED, limit=341)
        self.head(368, 'Does the result depend on the cutoff?')
        self.para(388, 'Within each recipe, remove the highest and lowest readings. Look for the biggest jump '
                       'between neighboring values. Among 74 recipes with enough repeats and 0.8–1.2 mol/kg '
                       'salt, the five originals had the largest ratios at −30, −20 and −10 °C. At −20 °C '
                       'they ranged from 2.03 to 2.50, versus at most 1.43 for the rest.', limit=445)
        self.para(461, 'The measurements do not establish freezing. A shortcut using only 0 and 20 °C gave '
                       '12 false alarms among 60 records in another collection. That collection lacks '
                       'comparable high-EC liquids. Measure conductivity in the cold and check phase changes directly.',
                  limit=510)
        self.band(524, 'First lab decision   /   Is there a benefit beyond simple EC dilution?',
                  'Use 36 randomized blocks of three independent preparations with 0.90 mol/kg LiPF₆. '
                  'Compare 63/7/30 with 70/0/30 and 63/0/37. Score the 24-hour endpoint at −20 °C. '
                  'Vary graphite contact and hold time, then check for thermal transitions.', height=83)
        self.para(632, 'Require zero low results for the candidate, a reduction of at least 20 percentage '
                       'points versus each control, paired statistical tests and preserved warm conductivity. '
                       'Even 0/36 leaves a 7.98% upper risk limit at 95% confidence for independent, '
                       'identically distributed preparations. A cell would still need separate tests.',
                  limit=705)
        self.end([('Analysis', PAGES+COLD+'analysis.md'), ('Blinded trial and scorer', PAGES+COLD+'experiment.md'),
                  ('Rahmanian et al. · data', DOI+'10.5281/zenodo.7244939'),
                  ('Ding et al. · carbon effects', DOI+'10.1149/1.1392579')])

    def inventory(self):
        self.begin('F22    /    INVENTORY MODEL',
                   'Can a smaller test cell show 100 mAh?',
                   'Prussian blue pellets can store charge in a tank of circulating liquid. If the opposite '
                   'tank runs out of room first, it hides part of what the pellets can do.')
        self.band(147, 'Proposed change   /   Start both loops at 36.1% oxidation',
                  'Keep 25 mL in the working loop. Use 0.100 M total potassium ferricyanide and '
                  'ferrocyanide in 1 M KCl. Count all the liquid in lines and electrodes. Compare with '
                  '50% oxidation at the same volumes, first without pellets and then with them.')
        charts.flow().pdf(self.c, L-6, H-240, W+12)
        self.head(555, 'First, count the charge available in each tank')
        self.para(575, 'With a 5–95% range for each loop average and 52.5 mL opposite the pellets, the '
                       '50% fill falls short even in its best inventory case. At 36.1%, the stated tolerances '
                       'leave room for 100 mAh. The solid may still exchange charge too slowly. '
                       'Neither line predicts actual capacity.', limit=630)
        self.para(646, 'Ergun and colleagues tested a larger 95 mL counter loop. The smaller volumes '
                       'here remain untested. Lowering the initial oxidation also changes the total charge '
                       'inventory. Count any external conditioning, reagent use and energy cost. Under '
                       'current, the limits need another check, shown on the next page.', color=MUTED)
        self.end([('Study and controls', TRACK+FLOW), ('Derivation', PAGES+FLOW+'METHOD.md'),
                  ('Uncertainty limits', PAGES+FLOW+'ROBUST.md'),
                  ('Ergun et al. · article', DOI+'10.1021/acsomega.5c08835')])

    def discharge(self):
        self.begin('F22    /    PROPOSED EXPERIMENT',
                   'Check both loops before discharge',
                   'At 50 mA and 20 mL/min, one pass can shift oxidation by about 1.6 percentage points. '
                   'Use a 55 mL counter loop and narrower limits for this flow test.')
        self.para(159, 'Keep the inlet and loop average within 6.6–93.4% on each side and verify the outlets '
                       'stay within 5–95%. At 52.5 mL this change cuts the lowest candidate ceiling to 97.27 mAh. '
                       'At 55 mL the lowest candidate ceiling is about 101.01 mAh. The highest at 50% is about 99.15 mAh.',
                  limit=207)
        charts.gradient().pdf(self.c, L-6, H-222, W+12)
        self.band(504, 'Keep both measurements, even when their difference looks sufficient',
                  'Suppose the two readings are 50.00% and 24.75%, each within one point, at 55 mL. '
                  'Their difference alone allows 101.54 mAh. Requiring both to fit the same inventory '
                  'lowers that limit to 99.56 mAh. The target is excluded in this calculated example.', height=82)
        self.head(615, 'What must hold for this test to mean anything?')
        self.para(634, 'Verify at least 0.099 M and 20 mL/min per loop. Require closed inventories within 1%, '
                       'initial fractions within one point, and at most 1 mAh drift before the blank plus 2 mAh '
                       'between runs. The solid must start at least 60 mAh above its repeatable low point and '
                       '0–15.5 mAh above its high point. None of these tolerances has been demonstrated here.',
                  limit=703)
        self.end([('Lab plan', PAGES+FLOW+'PILOT.md'), ('Reversal bound', PAGES+FLOW+'REVERSAL.md'),
                  ('Interactive worksheet', PAGES+FLOW+'ASSAY.md'),
                  ('Prior work and patents', BASE+'tree/main/research/patents/solutions/')])

    def finish(self):
        self.electrolyte()
        self.test()
        self.inventory()
        self.discharge()
        self.c.save()


def build(fonts):
    for key, file in [('Sans', 'LiberationSans-Regular'), ('SansB', 'LiberationSans-Bold'),
                      ('SerifB', 'LiberationSerif-Bold')]:
        pdfmetrics.registerFont(TTFont(key, str(fonts/(file+'.ttf'))))
    charts.verify()
    out = BytesIO()
    Brief(out).finish()
    return out.getvalue()


if __name__ == '__main__':
    p = ArgumentParser(description=__doc__)
    p.add_argument('--fonts', type=Path, default=Path('/usr/share/fonts/truetype/liberation'))
    p.add_argument('--write', action='store_true')
    args = p.parse_args()
    pdf = Path(__file__).with_name('brief.pdf')
    os.environ['SOURCE_DATE_EPOCH'] = '1798761600'  # 2027-01-01 UTC
    data = build(args.fonts)
    if args.write:
        pdf.write_bytes(data)
    if pdf.read_bytes() != data:
        raise ValueError('PDF differs. Check fonts and ReportLab version, then review before replacing.')
    print('Verified the illustrated brief')
