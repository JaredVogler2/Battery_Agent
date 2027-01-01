"""Dimensioned SVG for the proposed 25/45 mL test. No plotting dependency."""
from pathlib import Path
from html import escape
import argparse

from inventory import inventory, assess, fill


def render():
    A, C = inventory(25, .1), inventory(45, .1)
    teal, orange, navy, grey = "#006b62", "#ae4812", "#1a3554", "#526782"
    lines = ['<svg xmlns="http://www.w3.org/2000/svg" width="1060" height="584" viewBox="0 0 1060 584">',
             '<title>How counter oxidation changes the inventory bounds</title>',
             '<desc>At 30% initial counter oxidation the blank and matched solid can both attain '
             'their separate maxima in the model. A 15 mAh excess in the incoming solid '
             'puts the loaded ceiling below 100 mAh there.</desc>',
             '<rect width="1060" height="584" fill="#ffffff"/>',
             '<g font-family="DejaVu Sans,Arial,sans-serif">']

    def label(x, y, string, color=navy, size=17, weight=400, anchor="start"):
        lines.append(f'<text x="{x:.2f}" y="{y:.2f}" text-anchor="{anchor}" '
                     f'font-size="{size}" font-weight="{weight}" fill="{color}">'
                     f'{escape(string)}</text>')

    def line(x1, y1, x2, y2, color, width=1, dash="none"):
        lines.append(f'<path d="M{x1:.2f},{y1:.2f} L{x2:.2f},{y2:.2f}" '
                     f'stroke="{color}" stroke-width="{width}" stroke-dasharray="{dash}"/>')

    def X(fraction):
        return 88 + 2200 * (fraction - .20)

    def Y(mAh):
        return 473 - 4.35 * (mAh - 40)

    label(34, 43, "One counter fill preserves both capacity ceilings", size=28, weight=700)
    label(34, 77, "Inventory model for 25 and 45 mL of 0.100 M mediator with 5–95% liquid limits", grey, 19)
    label(34, 105, "Maximum swing (mAh)", grey, 16, 600)
    for q in (40, 60, 80, 100, 120):
        label(71, Y(q)+6, str(q), grey, 16, anchor="end")
        line(88, Y(q), 748, Y(q), "#d7e0e9")
    line(88, Y(100), 748, Y(100), grey, 2, "7 6")
    label(763, Y(100)+5, "100 mAh test target", grey, 16)
    ystar = fill(A, C)
    line(X(ystar), 125, X(ystar), 473, "#97a9bb", 2, "4 4")
    label(X(ystar)+7, 119, "30% fill", navy, 16, 700)
    for pct in (20, 25, 30, 35, 40, 45, 50):
        label(X(pct/100), 499, str(pct), navy if pct == 30 else grey, 16,
              700 if pct == 30 else 400, "middle")
    for i, h, txt, color in ((2, 0, "Matched solid", teal),
                             (2, 15, "15 mAh solid excess", orange),
                             (1, 0, "Liquid only", navy)):
        v = [assess(A, C, p, 80, h)[i] for p in (.20, ystar, .50)]
        for left, right, q1, q2 in zip((.20, ystar), (ystar, .50), v, v[1:]):
            line(X(left), Y(q1), X(right), Y(q2), color, 4)
        for p, q in zip((.20, ystar, .50), v):
            lines.append(f'<circle cx="{X(p):.2f}" cy="{Y(q):.2f}" r="5.5" fill="{color}"/>')
        label(X(ystar)-11, Y(v[1]) + (-12 if h == 0 else 23), f"{v[1]:.1f}",
              color, 17, 700, "end")
        label(763, Y(v[2])+6, txt, color, 18, 700)
    label(418, 534, "Starting ferricyanide in the counter tank (%)", navy, 19, 600, "middle")
    label(34, 570, "Both solid scenarios start with 80 mAh of oxidized charge above the solid floor.", grey, 16)
    return "\n".join(lines + ["</g>", "</svg>", ""])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    target = Path(__file__).with_name("counter.svg")
    data = render().encode("utf-8")
    if args.write:
        target.write_bytes(data)
    if target.read_bytes() != data:
        raise SystemExit("Capacity figure differs")
