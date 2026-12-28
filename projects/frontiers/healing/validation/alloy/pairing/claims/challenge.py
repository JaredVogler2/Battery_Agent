"""Quantitative tests of coating, blend additivity and the F17 mass ceiling."""
import argparse
import csv
from pathlib import Path
import xml.etree.ElementTree as ET

from evidence import HERE, emit

# US 2026/0103394 A1, p.21, Tables 1 and 2. Bare means no added sulfide shell.
# Example, shape, coverage (%), capacity (mAh/g), R50 and R80 (ohm).
COATING = [
    ("Ex1", "plate", 89, 227, 28, 32),
    ("Ex2", "plate", 17, 227, 28, 36),
    ("CE1", "plate", 0, 226, 33, 47),
    ("CE2", "sphere", 23, 197, 29, 40),
    ("CE3", "sphere", 0, 195, 24, 33),
]

# Jobst et al., Table 1. NMC, LMFP, LMO mass parts, specific capacity and +/-.
PARENTS = [(100,0,0,170.14,.67), (0,100,0,151.27,.30), (0,0,100,105.41,.08)]
MIXED = [(75,12.5,12.5,165.57,.12), (12.5,75,12.5,149.25,.29),
         (12.5,12.5,75,118.49,3.72), (33.3,33.3,33.3,136.45,11.95)]
PHI = 1.5 / 1.762
HARDWARE = .10


def fmt(rows):
    for row in rows:
        yield [f"{x:.8f}" if isinstance(x, float) else x for x in row]


def coatings():
    for i,j in [(0,2), (1,2), (3,4)]:
        a,b = COATING[i], COATING[j]
        yield (*a[:3], b[0], *delta(i,j))
    # Same coating treatment stated in [0203], different resulting coverage.
    p,s = list(delta(1,2)),list(delta(3,4))
    yield ("Ex2-CE1 minus CE2-CE3", "interaction", "", "", *(x-y for x,y in zip(p,s)))


def delta(i,j):
    return (x-y for x,y in zip(COATING[i][3:], COATING[j][3:]))


def blends():
    for a,b,c,q,e in MIXED:
        f = [v/(a+b+c) for v in (a,b,c)]
        total = sum(x*r[3] for x,r in zip(f,PARENTS))
        spread = e + sum(x*r[4] for x,r in zip(f,PARENTS))
        yield a,b,c,q,total,q-total,q-total-spread,q-total+spread


def reference(folder):
    """Read the two numeric cells per row and the active-material ratio."""
    root = ET.parse(folder / "7497172.xml")
    tab = root.find(".//table-wrap")
    rows = []
    for row in tab.findall(".//tr")[1:]:
        cells = ["".join(c.itertext()).strip() for c in row]
        rows.append(tuple(map(float, cells[1].split(":") + cells[4].split("±"))))
    if rows != PARENTS + MIXED:
        raise ValueError("Table 1 transcription")


def normalized(f, loadings):
    """Convert dry active mass fractions to electrical input weights."""
    if len(f) != len(loadings) or not f or not min(f) >= 0 or not abs(sum(f)-1) < 1e-10:
        raise ValueError("Mass fractions")
    if not min(loadings) > 0:
        raise ValueError("Loadings")
    t = [x/p for x,p in zip(f,loadings)]
    return [v/sum(t) for v in t]


def needed_fraction(oxide, mass, phi, bound, goal):
    """Lower bound on required fraction at the nominal upper energy, mass change only."""
    denominator = 1/phi + (1000*bound/goal-mass)*(1-HARDWARE)/oxide
    if not denominator > 0:
        raise ValueError("No finite positive active fraction reaches the goal")
    return 1/denominator


FORMULAS = [("nominal", PHI), ("US20240347720A1",82.1/100.1),
            ("US20250174628A1",.811), ("US20260103394A1",.81)]


def headroom():
    """Pure Al sensitivities at a 300 Wh/kg target, one perturbation at a time."""
    with (HERE.parent / "certificate.csv").open() as f:
        for r in csv.DictReader(f):
            if r["vertex"] != "Al" or r["O2_case"] != "digitized":
                continue
            p,M,E,q = (float(r[k]) for k in ("positive_mg_cm2","total_mg_cm2",
                                             "net_upper_mWh_cm2","base_mAh_cm2"))
            for doc,phi in FORMULAS:
                mass = M + p*(1/phi-1/PHI)/(1-HARDWARE)
                room = E-.3*mass
                dry = (1-HARDWARE)*room/.3
                yield (r["V_min"],doc,phi,mass,1000*E/mass,room,dry,100*dry/p,1000*room/q)


def stack():
    """Mass-only sensitivities to the three sulfide positive formulations."""
    cases = {}
    with (HERE.parent / "certificate.csv").open() as f:
        for row in csv.DictReader(f):
            k = (float(row["V_min"]),row["O2_case"])
            cases.setdefault(k,{})[row["vertex"]] = tuple(
                float(row[key]) for key in ("positive_mg_cm2","total_mg_cm2","net_upper_mWh_cm2"))
    for (cutoff,correction),data in sorted(cases.items()):
        p,M,E = zip(*(data[host] for host in ("Al","Mo","O2")))
        for _,phi in FORMULAS:
            masses = [m + x*(1/phi - 1/PHI)/(1-HARDWARE) for m,x in zip(M,p)]
            pure = E[0]*1000/masses[0]
            for f in ((.75,.125,.125),(.125,.75,.125),(.125,.125,.75),(1/3,)*3):
                w = normalized(f,p)
                def mix(values):
                    return sum(a*b for a,b in zip(w,values))
                oxide,mass,bound = map(mix,(p,masses,E))
                need = pure*mass/1000 - bound
                yield (cutoff, correction, phi, *f, *w, oxide, mass, bound,
                       pure, 1000*bound/mass, need, 1000*need/oxide,
                       .3*mass-bound,
                       needed_fraction(oxide,mass,phi,bound,pure),
                       needed_fraction(oxide,mass,phi,bound,300.))


def voltage(folder):
    """Compare red and blue traces only over a common interior charge span."""
    import numpy as np
    from PIL import Image
    a = np.asarray(Image.open(folder / "j2.jpg").convert("RGB"),dtype=int)
    if a.shape != (342,709,3):
        raise ValueError("Changed raster")
    for rate,ystart,ystop,qend in [("C/10",2,102,110),("C/10",2,102,150),("3C",163,313,110)]:
        for threshold in (15,25,40):
            tracks, gaps = [], []
            # Horizontal ticks at x=25 for zero and x=226.5 for 140 mAh/g.
            xmin,xmax = (25+q*201.5/140 for q in (10,qend))
            knots = np.r_[xmin,np.arange(np.ceil(xmin),np.ceil(xmax)),xmax]
            for color in (0,2):
                xx,yy = [],[]
                for x in range(35,247 if rate=="C/10" else 190):
                    pix = a[ystart:ystop,x,:]
                    strength = pix[:,color]-np.maximum(pix[:,1],pix[:,2-color])
                    ys = np.flatnonzero(strength>threshold)
                    if len(ys):
                        xx.append(x)
                        yy.append(ystart + float(np.median(ys)))
                if min(xx)>xmin or max(xx)<xmax:
                    raise ValueError("Color stops before the integration window")
                gaps.append(max(j-i-1 for i,j in zip(xx,xx[1:]) if j>xmin and i<xmax))
                tracks.append(np.interp(knots,xx,yy))
            # Positive means red measurement above blue weighted profile.
            diff = tracks[1] - tracks[0]
            px = float(np.trapezoid(diff,knots)/(xmax-xmin))
            dv = px/117.5
            yield (rate,10,qend,threshold,*gaps,dv*1000,dv*(qend-10),
                   (px-4)/117.5*1000, (px+4)/117.5*1000)


def run(folder=None,write=False):
    emit("coating", "row shape coverage_pct reference dQ_mAh_g dR50_ohm dR80_ohm",
         coatings(),write)
    emit("table", "NMC_parts LMFP_parts LMO_parts measured_mAh_g linear_mAh_g "
         "residual_mAh_g adverse_low_mAh_g adverse_high_mAh_g",fmt(blends()),write)
    emit("headroom", "cutoff_V source active_fraction stack_mg_cm2 Al_Wh_kg "
         "energy_margin_mWh_cm2 dry_margin_mg_cm2 dry_margin_pct_oxide "
         "mean_V_margin_mV_at_fixed_q",fmt(headroom()),write)
    emit("breakpoints", "cutoff_V O2_case active_fraction mass_Al mass_Mo mass_O2 "
         "weight_Al weight_Mo weight_O2 oxide_mg_cm2 stack_mg_cm2 upper_mWh_cm2 "
         "Al_Wh_kg upper_Wh_kg gap_vs_Al_mWh_cm2 gap_vs_Al_Wh_kg_oxide "
         "signed_gap_vs_300_mWh_cm2 phi_needed_vs_Al phi_needed_vs_300", fmt(stack()),write)
    if folder:
        reference(folder)
        emit("interval", "rate qstart_mAh_g qend_mAh_g color_threshold red_max_gap_px "
             "blue_max_gap_px mean_delta_mV excess_Wh_kg_active adverse_low_mV adverse_high_mV",
             fmt(voltage(folder)),write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--sources",type=Path)
    p.add_argument("--write",action="store_true")
    a = p.parse_args()
    run(a.sources,a.write)
