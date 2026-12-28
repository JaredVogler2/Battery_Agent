"""Original summary of calculated ratios and thresholds."""
from core import HERE
from kim import benchmark
from assay import witness


def render():
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="970" height="442" viewBox="0 0 970 442" role="img" aria-labelledby="title desc">',
           '<title id="title">Two tests for the silicon inventory</title>',
           '<desc id="desc">The first charge exceeds the 3.75 Li per Si limit in two published cells. '
           'A separate measurement of underused silicon would be needed to bound the source of discharge.</desc>',
           '<rect width="970" height="442" fill="#f6f8f8"/>',
           '<g font-family="DejaVu Sans, sans-serif" fill="#163549">']

    def label(x, y, txt, size=15, bold=False, color="#163549"):
        out.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
                   f'font-weight="{700 if bold else 400}">{txt}</text>')

    def rect(x, y, w, h, fill):
        out.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" fill="{fill}"/>')

    label(32, 40, "Can silicon alone account for the charge?", 25, True)
    label(33, 69, "Kim et al.   •   High-loading silicon / NMC811   •   First cycle   •   Material basis")
    rect(32, 92, 906, 1, "#bdd0d2")
    label(32, 127, "A    First charge  (mAh/cm²)", 18, True)
    label(512, 127, "B    Unused silicon needed for a signal", 18, True)
    label(32, 155, "Assume up to 3.75 Li per Si atom", 14)
    label(512, 155, "Minimum fraction under two sets of assumptions", 14)
    for i, r in enumerate(z for z in benchmark() if z[1] == 0):
        y = 196 + 77 * i
        label(32, y + 9, f"{r[0]} °C", 15, True)
        rect(95, y - 11, 26 * r[9], 27, "#15816d")
        rect(95 + 26 * r[9], y - 11, 26 * (r[2] - r[9]), 27, "#cc6137")
        label(104, y + 8, f"{r[9]:.2f}", 15, True, "white")
        label(105 + 26 * r[2], y + 8, f"{r[2]:.2f}", 15, True)
        label(95, y + 39, f"{r[13]:.2f} above the host limit", 14)
        for j, (mode, nu, limit) in enumerate([("central", 3.75, 0), ("stress", 4.4, 0.25)]):
            v = next(a[7] for a in witness() if a[:2] == (r[0], mode) and a[4:7] == (nu, limit, limit))
            color = "#397393" if j == 0 else "#5a427a"
            label(512, y + 1 + j * 26, ["Base", "Stress"][j], 14)
            rect(578, y - 12 + j * 26, v * 950, 15, color)
            label(587 + v * 950, y + 1 + j * 26, f"{v * 100:.1f}%", 14, True)
    rect(32, 341, 906, 1, "#bdd0d2")
    label(32, 373, "A    The orange part can include irreversible reactions. It cannot establish lithium metal.", 15)
    label(32, 401, "B    These are thresholds for a proposed measurement. No bulk fraction was inferred.", 15)
    out += ["</g>", "</svg>"]
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    (HERE / "inventory.svg").write_text(render())
