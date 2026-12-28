"""F17 inventory accounting. Specific host capacities in mAh/g of starting powder."""
import csv
import io
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
LI, SI, O = 6.94, 28.085, 15.999
SILICIDE = 21 * LI + 5 * SI
F = 96485.33212 / 3.6  # mAh/mol
ENDPOINTS = (3.75, 4.2, 4.25, 4.4)
AREA = math.pi / 4  # cm² for 10 mm circular Ham cells, NOT assigned to Zhang cells
P = 3.7  # mAh/cm², Lee


def read(name):
    with (HERE / name).open() as source:
        yield from csv.DictReader(source)


def table(rows):
    f = io.StringIO()
    out = csv.writer(f, lineterminator="\n")
    for row in rows:
        out.writerow([f"{x:.9g}" if isinstance(x, float) else x for x in row])
    return f.getvalue().encode()


def hosts(x=0, ox=0):
    """Moles per gram for a material Li_x Si O_ox before charging."""
    if not (math.isfinite(x) and x >= 0 and math.isfinite(ox) and ox >= 0):
        raise ValueError("Invalid starting composition")
    n = 1 / (SI + LI * x + O * ox)
    return n, x * n, ox * n


def mix(A, B, w):
    if not 0 <= w <= 1:
        raise ValueError("Invalid mass fraction")
    return tuple(w * a + (1 - w) * b for a, b in zip(A, B, strict=True))


def net(atoms, nu):
    n_si, n_li, n_o = atoms
    return F * (nu * n_si + 2 * n_o - n_li)


def rich(share_si):
    return mix(hosts(), hosts(4.2), share_si)


def tie(q1, q2, h1, h2):
    """Other mass or thickness where q1/(H+h1) and q2/(H+h2) agree."""
    if q2 == q1:
        raise ValueError("No unique crossover")
    return (q1 * h2 - q2 * h1) / (q2 - q1)


def acceptance():
    yield ("host", "stress", "pressure_MPa_cm2_mAh", "down_mAh_g", "up_mAh_g",
           "NP_if_up_basis", "mg_cm2_for_3p7_down", "bulk_density_to_take_3p7",
           "bulk_density_for_2p08_up", "bulk_density_for_2p08_down", "qin_mAh_cm2",
           "qout_mAh_cm2", "ICE_est", "implied_NCM_mg_cm2", "down_over_full_if_up_basis")
    for row in read("pixels.csv"):
        k = row["host"]
        stress = {"Si": 0.74, "SiO": 0.64, "alloy": 0.51, "SiO2": 0.37}[k]
        h = {"Si": 60.5, "SiO": 67.2}.get(k)
        for d in (-1, 0, 1):
            # Low stress row means lower down, larger up, larger full-cell input.
            down = max(0, float(row["s20_down_x"]) - 160 + d * 4) * 1000 / (509 - 2 * d)
            up = (float(row["s20_up_x"]) - 160 - d * 4) * 1000 / (509 + 2 * d)
            R = 2.08 * down / up
            values = ("",) * 3
            if h:
                rho = P * 1e4 / (h * down)
                values = rho, P * 1e4 * 2.08 / (h * up), rho * 2.08
            measures = ("",) * 5
            if row["s18_charge_x"]:
                qi = (float(row["s18_charge_x"]) - 605 - d * 4) * 4 / (340 + 2 * d)
                qo = (float(row["s18_discharge_x"]) - 605 + d * 4) * 4 / (340 - 2 * d)
                specific = (306 - float(row["s18a_capacity_y"]) - d * 4) * 200 / (254 + d * 2)
                measures = qi, qo, qo / qi, qo * 1000 / specific, R * P / qi
            yield (k, d, stress, down, up, R, P * 1000 / down, *values, *measures)


def speciation():
    yield ("host", "nu", "mol_Si_per_g", "mol_Li_per_g", "mol_O_per_g",
           "max_net_mAh_g", "min_mg_cm2_for_P", "min_mg_cm2_for_2p08P")
    for name, atoms in [("Si", rich(0.5)), ("SiO", mix(hosts(0, 1), hosts(4.2), 0.25)),
                        ("SiO2", mix(hosts(0, 2), hosts(4.2), 0.25)),
                        ("alloy", hosts(4.2)), ("Zhang", rich(0.25)), ("Ham", hosts(1))]:
        for v in ENDPOINTS:
            q = net(atoms, v)
            yield (name, v, *atoms, q, P * 1000 / q if q > 0 else "",
                   2.08 * P * 1000 / q if q > 0 else "")
