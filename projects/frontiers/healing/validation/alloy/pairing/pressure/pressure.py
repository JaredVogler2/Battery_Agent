"""F17 pressure audit, 28 Dec 2026. Units mm, N, MPa, g, J and Wh.

Offline verification is the default. Use --write for aggregate tables and
--source FILE for optional independent motion extraction (openpyxl).
"""
import argparse
import csv
import hashlib
from io import StringIO
from math import sqrt
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORKBOOK = "d2cb6c37f0dcccdde6b44f33383746067c7a935e06a65370dd1f367c74455c7f"
FACES = 44
AA = 50 * 100                   # positive footprint
A, B = 52, 102                  # overhanging negative
OUT = A * B
CM2 = FACES * AA / 100
LOADING = 22.345195936139334
NET = 13.766000211404526
DENSITY = 38.27381706379779  # dry mg per positive cm²
ENERGY = NET * CM2 / 1000
DRY = DENSITY * CM2 / 1000
LIMIT = ENERGY * 1000 / 300
FILM = 2 * 10.5 * OUT / 100 / 1000
ROOM = .9 * LIMIT - DRY         # 10% of final mass reserved EXCLUDING frame
HEIGHT = 5.8                    # comparison case, not inferred from mass
RHO, ALLOW = .00281, 275.       # 7075-T6 in Kravchyk et al.
K = {1: .3, 2: 1.25, 3: 3.75}  # MPa in H. Wang et al. Fig. 1c
SWING = (50.650, 44.182, 39.307)  # cycle 3, measured max minus min in micrometres
RHO_C, E, G = .00159, 171420., 5290.  # Corrado et al., UD IM7/8552
SIG, TAU = 600., 44.8           # illustrative caps, not design allowables


def read_motion(path):
    """Use every cycle-3 data row, no smoothing. Check Fig. 1b against 1c."""
    if hashlib.sha256(path.read_bytes()).hexdigest() != WORKBOOK:
        raise ValueError("Unrecognized source data")
    import openpyxl
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    try:
        b = list(wb["Fig1b"].values)[1:]
        c = list(wb["Fig1c"].values)
    finally:
        wb.close()
    out = []
    for n, lab in enumerate(("LP", "OP", "HP"), 1):
        j = 14 * (n - 1)
        if c[0][j] != lab or not c[1][j+11].startswith("Expansion_Dil/"):
            raise ValueError("Unexpected Fig. 1c columns")
        s = [v[j:j+12] for v in c[2:] if v[j] == 3]
        if n == 3 and s != b:
            raise ValueError("HP records disagree between figures")
        step = [v[3] for v in s]
        if sorted(set(step)) != [1, 2] or step != sorted(step):
            raise ValueError("Wrong current segments")
        z = [v[11] for v in s]
        end = z[step.index(2)-1]
        out.append(tuple([lab, K[n], len(s)] + [round(x, 3) for x in
                          (end-z[0], z[-1]-end, z[-1]-z[0], max(z)-min(z))]))
    return out


def rods(p, area, height):
    """Per pouch. Total tensile area of the ties times clear length per pouch."""
    return p * area / ALLOW * RHO * height


def static(p, n, height=HEIGHT):
    """Kravchyk-type strength screen rescaled to this footprint."""
    t = A * sqrt(.25 * p / 700.)
    end = 2 * OUT * t * .00155 / n
    tie = rods(p, OUT, height)
    return t, end, tie, end + 1.45 * tie


def cut_mass(p, a, b, n, shear=TAU):
    """Pair of end regions. Perimeter returns only. See proof in README."""
    if not (0 < a <= b and n > 0 and shear > 0):
        raise ValueError("Geometry or strength invalid")
    distance = a / 4 - a*a/(12*b)
    return 2 * p * a*b * distance * RHO_C / (n * shear)


def min_energy(force, stroke_mm, r):
    """Minimum peak J per pouch in a linear elastic one-port."""
    if not (force > 0 and stroke_mm >= 0 and 0 < r <= 1):
        raise ValueError("Require positive force and ratio <=1")
    return force * stroke_mm * (1+r)**2 / (2000 * r)


def specific(stress, modulus, density):
    """J/kg for a uniform uniaxial stress in the stated linear elastic solid."""
    return stress**2 / (2 * modulus * density)


def strip(p, bow=.05):
    """Simply supported beam strips, bending plus shear, width one."""
    if p <= 0 or bow <= 0:
        raise ValueError("Require positive pressure and bow allowance")
    def deflection(t):
        return 5*p*A**4/(32*E*t**3) + p*A**2/(8*(5/6)*G*t)
    t = max(A*sqrt(.75*p/SIG), .75*p*A/TAU)
    lo, hi = t, t
    while deflection(hi) > bow:
        hi *= 2
    for _ in range(60):
        mid = (lo+hi)/2
        if deflection(mid) > bow:
            lo = mid
        else:
            hi = mid
    return hi, deflection(hi), .75*p*A**2/hi**2, .75*p*A/hi


def gas(p, stroke_mm, r=.2, gamma=1.4):
    """Ideal reservoir comparator, absolute gas pressure, equal piston area."""
    ambient = .101325
    initial = p + ambient
    final = p*(1+r) + ambient
    gap_mm = stroke_mm / (1 - (initial/final)**(1/gamma))
    grams = initial * OUT * gap_mm * 1e-3 * 28.0134/(8.314462618*298.15)
    return gap_mm, grams


def benchmark():
    yield ("p_MPa", "series_pouches", "h_mm", "positive_force_kN", "outer_force_kN",
           "Al_ties_g", "perimeter_ends_floor_g", "K_plate_mm", "K_ends_g", "K_frame_g",
           "Whkg_10pct_pkg", "Whkg_film_only", "max_h_ties_positive_mm",
           "min_oxide_density_g_cm3")
    foil_sep = 22*.015 + 23*.006 + FACES*.020
    for p in (1, 5, 50):
        h_cap = ROOM / rods(p, AA, 1.)
        # Give only positive oxide the entire residual coating space over its footprint.
        needed = FACES * LOADING / (100 * (h_cap - foil_sep))
        for n in (1, 5, 20, 40, 80):
            for h in (4., HEIGHT, 8.):
                t, e, tie, m = static(p, n, h)
                yield (p, n, h, p*AA/1000, p*OUT/1000, tie, cut_mass(p, A, B, n),
                       t, e, m, .9*1000*ENERGY/(DRY+m), 1000*ENERGY/(DRY+FILM+m),
                       h_cap, needed)


def motion():
    yield ("p_min_MPa", "r", "stroke_case", "um_per_pouch", "linear_peak_J",
           "min_Jkg_whole_frame", "g_if_all_Al275", "g_if_all_UD600",
           "g_if_all_UD1400", "max_um_UD600", "min_Jkg_K_spring_only",
           "min_Jkg_K_spring_after_Al_ties")
    al = specific(ALLOW, 72000., RHO)
    ud = specific(SIG, E, RHO_C)
    for p in (1, 5, 50):
        for r in (.2, .06, .008):
            tie = rods(p*(1+r), OUT, HEIGHT)
            for case, um in (("small", 5.), ("HP_absolute", SWING[2]),
                             ("HP_scaled", SWING[2]*HEIGHT/4),
                             ("2percent", 20*HEIGHT)):
                u = min_energy(p*OUT, um/1000, r)
                yield (p, r, case, um, u, 1000*u/ROOM, 1000*u/al, 1000*u/ud,
                       1000*u/specific(1400., E, RHO_C), um*ud*ROOM/(1000*u),
                       1000*u/(.25*tie), max(0., 1000*u-al*tie)/(.25*tie))


def regulated():
    yield ("p_min_MPa", "r", "series_pouches", "t_mm", "bow_mm", "sigma_MPa",
           "tau_MPa", "ends_g", "gas_gap_mm_pouch", "gas_g", "ties_g", "subtotal_g",
           "room_g_10pct", "room_g_film", "K_frame_peak_g")
    for p in (1, 5):  # omit the 50 MPa regime, t would exceed the span
        for r in (.2, .06):
            peak = p*(1+r)
            t, w, stress, shear = strip(peak)
            gap, grams = gas(p, SWING[2]*HEIGHT/4000, r)
            for n in (1, 20, 40, 80):
                end = 2*OUT*t*RHO_C/n
                tie = rods(peak, OUT, HEIGHT + gap + 2*t/n)
                m = end + grams + 1.2*tie
                yield (p, r, n, t, w, stress, shear, end, gap, grams, tie, m,
                       ROOM-m, LIMIT-DRY-FILM-m, static(peak, n)[-1])


def formatted(rows):
    text = StringIO()
    w = csv.writer(text, lineterminator="\n")
    for row in rows:
        w.writerow([f"{x:.8f}" if type(x) is float else x for x in row])
    return text.getvalue()


def tables(source=None):
    for name, gen in (("static", benchmark), ("stroke", motion), ("frame", regulated)):
        yield name+".csv", formatted(gen())
    if source:
        yield "motion.csv", formatted([("Wang_2026", "p_MPa", "n3", "charge_um",
                                        "discharge_um", "net_um", "swing_um"),
                                       *read_motion(source)])


def check(source=None, write=False):
    for name, data in tables(source):
        path = HERE/name
        if write:
            path.write_text(data)
        elif data != path.read_text():
            raise ValueError(f"Table mismatch in {name}")
    with (HERE/"motion.csv").open() as f:
        if tuple(float(r["swing_um"]) for r in csv.DictReader(f)) != SWING:
            raise ValueError("Mismatch with literature challenge")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--source", type=Path)
    args = parser.parse_args()
    check(args.source, args.write)
    print("Checked pressure audit tables")
