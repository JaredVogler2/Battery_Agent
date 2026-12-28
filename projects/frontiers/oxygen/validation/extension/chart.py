"""A new chart of calculated contrasts, constructed from the summary tables."""
from extension import HERE, read, tables, primary


def render(data):
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="496" viewBox="0 0 1120 496">',
           '<title>Energy from extending the Li-rich pouch discharge from 3 to 2 volts</title>',
           '<desc>By cycle 400, the deep profile adds 23.44 watt hours overall. Its energy above '
           '3 volts is lower by 2.94 watt hours. At the modeled conversion efficiency the net '
           'gain is 20.25 watt hours. A separate set of bars shows shares of low-voltage energy.</desc>',
           '<rect width="1120" height="496" fill="white"/>',
           '<g font-family="DejaVu Sans,Arial,sans-serif">']
    navy, muted, green, brown = "#142e48", "#536780", "#006e64", "#98500d"

    def label(x, y, s, color=navy, anchor="start", size=15, bold=0):
        svg.append(f'<text x="{x}" y="{y:.1f}" fill="{color}" text-anchor="{anchor}" font-size="{size}" '
                   f'font-weight="{700 if bold else 400}">{s}</text>')

    def line(x, y, x2, y2, color="#d7e1e8", width=1):
        svg.append(f'<path d="M{x:.1f} {y:.1f} L{x2:.1f} {y2:.1f}" stroke="{color}" stroke-width="{width}"/>')

    def rect(x, y, w, h, color):
        svg.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{color}"/>')

    label(22, 34, "How much extra energy reaches the load?", size=22, bold=1)
    label(22, 64, "40 Ah graphite pouches  ·  deep minus shallow (Wh)", muted, size=16)
    line(567, 18, 567, 478)
    label(592, 34, "Energy below 3 V", size=22, bold=1)
    label(592, 64, "Share of each full discharge", muted, size=16)
    summary = [r for r in data["comparisons.csv"] if r["study"] == "Song40"]
    conv = [r for r in data["conversion.csv"] if primary(r)]
    for value in [-5, 0, 5, 10, 15, 20, 25]:
        y = 339 - value * 8.35
        line(60, y, 539, y, muted if value == 0 else "#d7e1e8")
        label(48, y + 5, value, muted, "end", 14)
    for x, name, color in [(35, "Whole curve", navy), (194, "At ≥3 V", brown), (327, "With model", green)]:
        rect(x, 89, 13, 13, color)
        label(x + 21, 101, name, color, size=15, bold=1)
    for j, (a, b) in enumerate(zip(summary, conv)):
        x = 122 + j * 119
        for k, (value, color) in enumerate([(a["full_gap"], navy), (a["high_gap"], brown),
                                            (b["usable"] - a["shallow"], green)]):
            y = 339 - 8.35 * value
            rect(x + (k - 1)*28 - 12, min(y, 339), 24, abs(339 - y), color)
        label(x, 406, f"Cycle {a['cycle']}", muted, "middle", 14)
    label(22, 450, "Series assistance assumes 85% stage efficiency and a 2%", muted, size=14)
    label(22, 472, "overhead. The shallow comparator has no conversion loss.", muted, size=14)
    for j, r in enumerate(conv):
        label_text = {"Song40": "40 Ah", "Song1p5": "1.5 Ah", "Zheng14": "14 Ah"}[r["study"]]
        suffix = "cycle " + str(r["cycle"]) if j < 7 else r["protocol"]
        y = 107 + 34*j + 12*(j >= 4) + 12*(j >= 7)
        color = navy if j < 4 else green if j < 7 else brown
        label(594, y+5, label_text + "  ·  " + suffix, color)
        w = r["tail_pct"] * 9.5
        rect(771, y - 8, w, 16, color)
        label(779 + w, y + 5, f"{r['tail_pct']:.1f}%", color, size=14, bold=1)
    label(592, 450, "The 14 Ah cells are independent first-cycle tests.", muted, size=14)
    label(592, 472, "They do not have a matched shallow-discharge arm.", muted, size=14)
    return "\n".join(svg + ["</g></svg>", ""])


if __name__ == "__main__":
    (HERE / "delivery.svg").write_text(render(tables(read())))
