"""A deterministic SVG of the calculated diameter and clock sensitivity."""
from fractions import Fraction as R
from html import escape
from retime import Meter
from sequence import Sequence
from solve import HERE


def chart():
    navy, blue, green, clay, quiet = "#132e43", "#246493", "#00796c", "#aa491a", "#536b79"
    panel = ['<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="515" viewBox="0 0 1080 515">',
             '<title>One more specimen or an independent end clock?</title>',
             '<desc>In a model with unknown delivery rate, the best worst-case width stops '
             'falling at 4.12 points without an end measurement and 2.84 points with one.</desc>',
             '<rect width="1080" height="515" fill="#fdfcf8"/>']

    def label(x, y, s, size=15, color=navy, weight=400, align="start"):
        panel.append(f'<text font-family="DejaVu Sans, sans-serif" font-size="{size}" x="{x}" y="{y}" '
                     f'text-anchor="{align}" font-weight="{weight}" fill="{color}">{escape(s)}</text>')

    def rule(a, b, c, d, tone="#d8e2e3", width=1, dot=False):
        style = ' stroke-dasharray="4 4"' if dot else ""
        panel.append(f'<path d="M{a:.3f} {b:.3f} L{c:.3f} {d:.3f}" stroke="{tone}" '
                     f'stroke-width="{width}"{style}/>')

    def marker(x, y, color):
        panel.append(f'<circle cx="{x:.3f}" cy="{y:.3f}" r="5" fill="{color}" '
                     f'stroke="#fdfcf8" stroke-width="1.2"/>')

    m = Meter(147, 153, R(1, 60), R(1, 4))
    hidden, timed = (Sequence(65, 100, m, flag) for flag in (False, True))
    top, bottom = float(hidden.floor(100)), float(timed.floor(100))
    label(38, 44, "When a better clock beats another sample", 28, weight=700)
    label(39, 76, "Modeled inventory at 81 minutes. Lower values mean less uncertainty.", 17, quiet)
    rule(39, 96, 1041, 96)
    rule(539, 118, 539, 432)
    label(39, 130, "Best worst-case width", 19, weight=700)
    label(572, 130, "Limit with many samples", 19, weight=700)
    label(39, 155, "Percentage points of reference charge", 14, quiet)
    label(572, 155, "Percentage points of reference charge", 14, quiet)

    def lx(n):
        return 82 + 81 * (n - 1)

    def ly(w):
        return 396 - 8.6 * float(w)

    for v in range(0, 26, 5):
        rule(82, ly(v), 488, ly(v))
        label(67, ly(v) + 5, str(v), 14, quiet, align="end")
    for n in range(1, 7):
        label(lx(n), 420, str(n), 14, quiet, align="middle")
    for obj, color in ((hidden, clay), (timed, green)):
        pts = [(lx(n), ly(obj.value(0, 100, n))) for n in range(1, 7)]
        for (x, y), (u, v) in zip(pts, pts[1:]):
            rule(x, y, u, v, blue if x == lx(1) else color, 3)
        for idx, (x, y) in enumerate(pts):
            marker(x, y, blue if idx < 2 else color)
    label(103, 199, "23.48 with either method", 15, blue, 700)
    label(177, 321, "6.90", 14, blue, 700)
    label(308, 344, "4.12  Charge only", 15, clay, 700)
    label(304, 391, "2.84  With end time", 15, green, 700)
    label(285, 447, "Fresh specimens", 15, navy, 700, "middle")

    def rx(sec):
        return 612 + 3.39 * sec

    def ry(w):
        return 395 - 105 * (float(w) - 2.5)

    for v in (2.5, 3, 3.5, 4, 4.5):
        rule(rx(0), ry(v), rx(120), ry(v))
        label(598, ry(v) + 5, f"{v:.1f}", 14, quiet, align="end")
    for sec in (0, 30, 60, 90, 120):
        label(rx(sec), 420, str(sec), 14, quiet, align="middle")
    clipped = [(v - .5) / 130 * 3600 for v in (bottom, top)]
    for p, w, color in zip(clipped, (bottom, top), (green, clay)):
        rule(rx(p), ry(w), rx(p), 395, color, 1.5, True)
    rule(rx(0), ry(bottom), rx(clipped[0]), ry(bottom), green, 4)
    rule(rx(clipped[0]), ry(bottom), rx(clipped[1]), ry(top), blue, 4)
    rule(rx(clipped[1]), ry(top), rx(120), ry(top), clay, 4)
    marker(rx(clipped[0]), ry(bottom), green)
    marker(rx(clipped[1]), ry(top), clay)
    label(624, 249, "No remaining clock benefit", 15, clay, 700)
    label(624, 271, f"at ±{clipped[1]:.2f} s or worse", 14, quiet)
    label(624, 324, "Full benefit through", 15, green, 700)
    label(624, 346, f"±{clipped[0]:.2f} seconds", 15, green, 700)
    label(818, 447, "End-time error limit (seconds)", 15, navy, 700, "middle")
    rule(39, 466, 1041, 466)
    label(39, 493, "Assumptions   147–153 points/h demand   ·   Recovery ≤65 points/h   ·   ±1 minute start   ·   ±0.25 point meter", 15, quiet)
    return "\n".join(panel + ["</svg>", ""])


if __name__ == "__main__":
    (HERE / "clock.svg").write_text(chart())
