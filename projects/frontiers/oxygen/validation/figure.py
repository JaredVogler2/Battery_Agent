"""Generate the F19 figure from tabulated evidence using only the standard library."""
from math import log10
from xml.sax.saxutils import escape

from coating import coating_mass
from validation import HERE, salt_ah, tables


def render(data):
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1120 492" width="1120" height="492">',
           '<title>Coating mass and electrolyte charge limits for two independent case studies</title>',
           '<desc>Small cores require more than 0.50 percent dense phosphate by mass for a 10 nanometre shell. '
           'A different electrolyte in a graphite pouch shows a late charging excess far above the one-pass '
           'oxalate carbon oxidation capacity of the two additives.</desc>',
           '<rect width="1120" height="492" fill="#fff"/>',
           '<g font-family="DejaVu Sans,Arial,sans-serif" fill="#17283c">']
    teal, ochre, navy, grey = "#006e64", "#994b10", "#234c78", "#64748b"

    def text(x, y, label, color="#17283c", anchor="start", size=15, weight=400):
        out.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}"'
                   f' font-weight="{weight}" fill="{color}">{escape(label)}</text>')

    def line(x1, y1, x2, y2, color="#dbe3ea", width=1, dash=""):
        dotted = f' stroke-dasharray="{dash}"' if dash else ""
        out.append(f'<path d="M{x1:.2f} {y1:.2f} L{x2:.2f} {y2:.2f}" fill="none" '
                   f'stroke="{color}" stroke-width="{width}"{dotted}/>')

    text(24, 34, "A   Can the dose cover each grain?", size=22, weight=700)
    text(584, 34, "B   Charging excess rises late in cycling", size=22, weight=700)
    text(24, 63, "Zhang oxide  ·  dense 10 nm AlPO₄ shell model", grey, size=16)
    text(584, 63, "Chen graphite pouch  ·  inferred excess charge", grey, size=16)
    line(560, 20, 560, 468)
    text(71, 98, "Required coating mass (% of core)", weight=600)
    text(633, 98, "Charge in minus discharge out (Ah per 10 cycles)", weight=600)

    def dx(d):
        return 71 + 452 * log10(d / .2) / log10(30 / .2)

    def dy(mass):
        return 369 - 255 * log10(mass / .1) / log10(30 / .1)

    for label, d1, d2 in [("features", .30, .49), ("aggregate", 8.17, 9.8)]:
        out.append(f'<rect x="{dx(d1):.1f}" y="114" width="{dx(d2)-dx(d1):.1f}" '
                   f'height="255" fill="#d8eeeb"/>')
        text((dx(d1) + dx(d2)) / 2, 146, label, teal, "middle", 13, 600)
    for value in [.1, .5, 1, 2, 5, 10, 20]:
        line(71, dy(value), 523, dy(value))
        text(60, dy(value) + 5, str(value), grey, "end", 14)
    for value in [.2, .5, 1, 2, 5, 10, 20, 30]:
        text(dx(value), 390, str(value), grey, "middle", 14)
    points = []
    for i in range(141):
        diameter = .2 * (30 / .2)**(i / 140)
        points.append(f"{dx(diameter):.2f},{dy(100 * coating_mass(diameter, 10)):.2f}")
    out.append(f'<polyline points="{" ".join(points)}" fill="none" stroke="{navy}" stroke-width="3.5"/>')
    for mass in [.50, .16]:
        line(71, dy(mass), 523, dy(mass), ochre, 2, "6 4")
        text(85, dy(mass) - 7, f"{mass:.2f}% dose", ochre, size=14, weight=600)
    text(297, 418, "Assumed smooth sphere diameter (µm)", anchor="middle", weight=600)
    text(24, 452, "Shading shows selected SEM widths. Projected features", grey, size=14)
    text(24, 473, "do not determine the area reached by liquid.", grey, size=14)

    def qy(q):
        return 369 - 255 * (q + .3) / 2.35

    for value in [0, .5, 1, 1.5, 2]:
        line(633, qy(value), 1085, qy(value), grey if not value else "#dbe3ea")
        text(622, qy(value) + 5, str(value), grey, "end", 14)
    for i in range(5):
        start, end = i * 10 + 1, (i + 1) * 10
        r = next(r for r in data["windows.csv"] if r["center_px"] == 2 and
                 r["start"] == start and r["end"] == end and r["capacity"] == "discharge")
        x = 677 + i * 91
        y, lo, hi = [qy(r[k]) for k in ("imbalance_Ah", "lower_Ah", "upper_Ah")]
        line(x, lo, x, hi, navy, 2)
        line(x - 7, lo, x + 7, lo, navy, 2)
        line(x - 7, hi, x + 7, hi, navy, 2)
        out.append(f'<circle cx="{x}" cy="{y:.1f}" r="6" fill="{navy}" stroke="white"/>')
        text(x, 390, f"{start}–{end}", grey, "middle", 14)
    line(633, qy(salt_ah(4)), 1085, qy(salt_ah(4)), ochre, 2, "6 4")
    text(653, 135, "One-pass carbon oxidation", ochre, weight=600)
    text(653, 157, "0.137 Ah for the entire fill", ochre, weight=600)
    line(648, 162, 648, qy(salt_ah(4)), ochre)
    text(1017, qy(1.55) + 5, "1.55", navy, "end", 17, 700)
    text(859, 418, "Cycles in the published trace", anchor="middle", weight=600)
    text(584, 452, "Capacity treated as discharge. Bars span adverse pixel and", grey, size=14)
    text(584, 473, "axis choices. Net charge does not measure lithium loss.", grey, size=14)
    return "\n".join(out + ["</g></svg>", ""])


if __name__ == "__main__":
    (HERE / "overview.svg").write_text(render(tables()))
