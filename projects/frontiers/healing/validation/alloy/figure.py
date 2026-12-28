"""Regenerate the inventory figure from the seven readings."""
from fractions import Fraction as F
import argparse
from xml.sax.saxutils import escape
from alloy import HERE, K, NAMED, RETAINED, RATIOS, RHI, read
from coupled import limits

INK, GRAY, RED, BLUE = "#142c3b", "#47606f", "#b04125", "#006c74"


def render():
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 520" '
           'width="1080" height="520" role="img" aria-labelledby="ttl desc">',
           '<title id="ttl">Two tests for lithium in silicon electrodes</title>',
           '<desc id="desc">Additional lithium explains at most 4.71 of a rise of at least 18. '
           'At high alloy content less room remains for incoming charge.</desc>',
           '<rect width="1080" height="520" fill="#f8fafb"/>']

    def label(x, y, content, size=16, color=INK, bold=0, anchor="start"):
        out.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
                   f'font-family="DejaVu Sans, sans-serif" text-anchor="{anchor}" '
                   f'font-weight="{700 if bold else 400}">{escape(str(content))}</text>')

    def line(x, y, t, u, color="#c5d3dc", width=1, dashed=False):
        dash = ' stroke-dasharray="6 5"' if dashed else ""
        out.append(f'<path d="M{x:.2f} {y:.2f}L{t:.2f} {u:.2f}" '
                   f'stroke="{color}" stroke-width="{width}"{dash}/>')

    data = read()
    i, j = [a.band() for a in data[1:3]]
    gap = float(j.dlo-i.dhi)
    dose = float((j.fhi-i.flo)*K*RHI*RETAINED)
    label(38, 43, "01   The unexpected rise", 23, bold=1)
    label(38, 76, "11.8% to 12.5% alloy in negative active mass", 16, GRAY)
    label(38, 136, "Minimum increase in first discharge", 16, bold=1)
    label(38, 246, "Maximum from extra lithium in the dose", 16, bold=1)
    for val, y, color in [(gap, 155, INK), (dose, 265, BLUE)]:
        line(38, y+16, 38+20*val, y+16, color, 32)
        label(49+20*val, y+22, f"{val:.2f}", 17, color, 1)
    line(38+dose*20, 321, 38+gap*20, 321, RED, 2)
    for v in (dose, gap):
        line(38+v*20, 311, 38+v*20, 330, RED, 2)
    label(38, 374, f"At least {gap-dose:.2f} still unexplained", 21, RED, 1)
    label(38, 408, "Rounding allowed on both axes. Largest common", 14, GRAY)
    label(38, 430, "mass ratio, all lithium feed retained.", 14, GRAY)
    line(505, 32, 505, 448)

    label(540, 43, "02   Less room on first charge", 23, bold=1)
    label(540, 76, "Dry mass, full access, no inactive sink, 3.75 Li per Si", 16, GRAY)
    x = lambda f: 602+float(f)*470
    y = lambda d: 370-float(d)*.86
    for d in (0, 100, 200, 300):
        line(602, y(d), x(.9), y(d))
        label(590, y(d)+5, d, 14, GRAY, anchor="end")
    for p in (0, 20, 40, 60, 80):
        label(x(p/100), 392, f"{p}%", 14, GRAY, anchor="middle")
    for p, col in [(NAMED, BLUE), (RETAINED, RED)]:
        r = RATIOS["dry"]
        base = limits(F(0), p, r)
        knots = [F(0), base.extra/(K*p*r), (base.room-base.supply)*NAMED/(p*base.room),
                 min(F(".9"), NAMED/p)]
        for l, h in zip(knots, knots[1:]):
            line(x(l), y(limits(l, p, r).ceiling()), x(h), y(limits(h, p, r).ceiling()),
                 col, 3, p == RETAINED)
    for row in data:
        out.append(f'<circle cx="{x(row.f):.2f}" cy="{y(row.d):.2f}" r="5" '
                   f'stroke="white" stroke-width="1" fill="{INK}"/>')
    label(x(.74)+32, y(237)-8, "237", 14, INK, 1)
    for x0, col, txt in [(545, BLUE, "Named alloy"), (697, RED, "All feed retained")]:
        line(x0, 426, x0+32, 426, col, 3, col == RED)
        label(x0+39, 431, txt, 14, col)
    label(895, 431, "●  Reported", 14)
    label(1020, 354, "Alloy wt%", 13, GRAY, anchor="end")
    line(38, 458, 1032, 458)
    label(38, 491, "mAh per g positive active  •  US 12,308,382 B2, Table 1  •  Lines show calculated discharge ceilings.", 16, GRAY)
    return "\n".join(out+["</svg>", ""])


def check(write=False):
    path = HERE / "balance.svg"
    data = render()
    if write:
        path.write_text(data)
    elif path.read_text() != data:
        raise ValueError(path.name)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--write", action="store_true")
    check(p.parse_args().write)
