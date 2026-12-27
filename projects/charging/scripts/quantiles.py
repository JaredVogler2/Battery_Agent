"""C35. Distribution-free conditional bounds for particle uptake. Standard library only."""
import argparse
import csv
import hashlib
import io
import math
import statistics
import xml.etree.ElementTree as ET
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
TABLE = BASE / "data/bam_s014_table7.csv"
TABLE_SHA = "86f946997149c744c5d54ff9eeedf78a77bf456ff32172f6cf682dde99d45b0c"
FIELDS = ("line_no", "d10_um", "d50_um", "d90_um")
MASSES = (.1, .4, .4, .1)
P_LEFT = (0, .1, .5, .9)
LENGTHS = (.1, .25, .5, 1., 2., 3., 5., 10.)


def extract(xml):
    """Read the European PMC JATS XML, preserving decimal strings and row order."""
    root = ET.parse(xml)
    if root.findtext(".//article-id[@pub-id-type='doi']") != "10.1007/s00216-025-05766-7":
        raise ValueError("unexpected DOI")
    table = root.find(".//table-wrap[@id='Tab7']")
    if table is None or "µm" not in "".join(table.itertext()):
        raise ValueError("Table 7 in micrometres required")
    rows = [["".join(c.itertext()).strip() for c in r] for r in table.iter("tr")]
    if len(rows) != 10 or rows[0] != ["Line no", "d10", "d50", "d90"]:
        raise ValueError("unexpected columns or row count")
    for j, col in enumerate(list(zip(*rows[1:8]))[1:], start=1):
        xs = list(map(float, col))
        # Individual rows and aggregate may have been rounded independently.
        if (abs(statistics.mean(xs) - float(rows[8][j])) > .01001 or
                round(statistics.stdev(xs), 2) != float(rows[9][j])):
            raise ValueError("unexpected laboratory summary")
    buf = io.StringIO()
    csv.writer(buf, lineterminator="\n").writerows([FIELDS, *rows[1:8]])
    return buf.getvalue().encode()


def read_table(raw):
    if hashlib.sha256(raw).hexdigest() != TABLE_SHA:
        raise ValueError("Table 7 differs from the reviewed seven-row extract")
    rows = list(csv.reader(io.StringIO(raw.decode())))
    return [(int(line), tuple(map(float, ds))) for line, *ds in rows[1:]]


def response(x):
    """Return U(x) and H(x)=U(x)-x U'(x)/3. x is diffusion length / radius."""
    if math.isnan(x) or x < 0:
        raise ValueError("nonnegative scaled length required")
    if x < .15:
        # Integrated Poisson transform. Omitted images below 6e-20 for U and H.
        return x*(6/math.sqrt(math.pi)-3*x), x*(4/math.sqrt(math.pi)-x)
    if x > 3:
        return 1., 1.
    terms = [math.exp(-(n*math.pi*x)**2) for n in range(1, 17)]
    u = 1 - 6/math.pi**2 * math.fsum(e/n**2 for n, e in enumerate(terms, 1))
    return u, u - 4*x*x*math.fsum(terms)


def volume_bounds(ds, length):
    if not (0 < ds[0] < ds[1] < ds[2] < math.inf and 0 < length < math.inf):
        raise ValueError("positive finite length and strictly increasing diameters required")
    f = [1., *(response(2*length/d)[0] for d in ds), 0.]
    low = math.fsum(m*u for m, u in zip(MASSES, f[1:]))
    high = math.fsum(m*u for m, u in zip(MASSES, f[:-1]))
    parts = [m*(u-v) for m, u, v in zip(MASSES, f, f[1:])]
    return low, high, f[2], parts


def number_max(ds, length):
    """Tight upper uptake if quantiles count particles. See section 4 of C35."""
    lo, hi = 0., ds[-1]
    for _ in range(62):
        c = (lo+hi)/2
        target = response(2*length/c)[1]
        diameters = [min(max(a, c), b) for a, b in zip((0., *ds), (*ds, math.inf))]
        weights = [m*d**3 for m, d in zip(MASSES, diameters)]
        ratio = math.fsum(w*response(2*length/d)[0]
                          for w, d in zip(weights, diameters)) / math.fsum(weights)
        if ratio < target:
            lo = c
        else:
            hi = c
    if abs(ratio-target) > 3e-14:
        raise ArithmeticError("number-weighted optimum residual")
    return ratio, c


def next_quantile(low, high, parts):
    """Choose one percentile to minimize worst remaining multiplicative floor range."""
    i = max(range(4), key=parts.__getitem__)
    b = high-low-parts[i]
    ratio = (b+math.sqrt(b*b+4*low*high))/(2*low)
    return i, P_LEFT[i]+MASSES[i]/(1+ratio), ratio


def one(line, ds, length):
    low, high, mono, parts = volume_bounds(ds, length)
    i, p, ratio = next_quantile(low, high, parts)
    num, c = number_max(ds, length)
    return dict(length_um=length, line_no=line, uptake_lo=low, uptake_hi=high,
                floor_lo=1/high, floor_hi=1/low, mono_d50_floor=1/mono,
                floor_lo_over_mono=mono/high, floor_hi_over_mono=mono/low,
                floor_factor=high/low, number_uptake_sup=num, number_floor_inf=1/num,
                number_cut_um=c, best_bin=i+1, next_percentile=100*p,
                next_floor_factor=ratio)


def summary(rows):
    def col(name):
        return [r[name] for r in rows]

    mono = col("mono_d50_floor")
    factors = col("floor_factor")
    after = col("next_floor_factor")
    return dict(length_um=rows[0]["length_um"], mono_min=min(mono), mono_max=max(mono),
                mono_lab_factor=max(mono)/min(mono),
                floor_envelope_lo=min(col("floor_lo")),
                floor_envelope_hi=max(col("floor_hi")),
                within_lab_factor_min=min(factors), within_lab_factor_max=max(factors),
                best_bin_min=min(col("best_bin")), best_bin_max=max(col("best_bin")),
                next_percentile_min=min(col("next_percentile")),
                next_percentile_max=max(col("next_percentile")),
                next_factor_min=min(after), next_factor_max=max(after))


def results(labs):
    details, summaries = [], []
    for length in LENGTHS:
        rows = [one(line, ds, length) for line, ds in labs]
        details.extend(rows)
        summaries.append(summary(rows))
    return {"quantiles.csv": details, "quantiles_summary.csv": summaries}


def encode(rows):
    stream = io.StringIO()
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(rows[0])
    for row in rows:
        writer.writerow(format(x, ".12g") for x in row.values())
    return stream.getvalue().encode()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--xml", type=Path, help="extract the input from local PMC12003504 XML")
    parser.add_argument("--write", action="store_true", help="write tables instead of verifying")
    opts = parser.parse_args()
    raw = extract(opts.xml) if opts.xml else TABLE.read_bytes()
    output = {TABLE: raw}
    for name, rows in results(read_table(raw)).items():
        output[BASE / "results" / name] = encode(rows)
    for path, content in output.items():
        if opts.write:
            if path != TABLE or opts.xml:
                path.write_bytes(content)
        elif path.read_bytes() != content:
            raise SystemExit(f"Mismatch: {path.name}")
    print(("Regenerated" if opts.write else "Verified") + " C35, 7 rows at 8 diffusion lengths.")


if __name__ == "__main__":
    main()
