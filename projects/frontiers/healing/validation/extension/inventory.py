"""Lithium-equivalent constraints. Masses in mg, charge in mAh.

The same algebra applies per unit area. This is a bookkeeping model, with
each extractable lithium atom providing one elementary charge.
"""
from math import isfinite
from common import records

F = 96485.33212 / 3.6      # mAh/mol
SI, LI, NA = 28.085, 6.94, 6.02214076e23
CL = F / (1000*LI)         # mAh per mg of Li
CS = F * 3.75 / (1000*SI)  # mAh per mg of Si at Li15Si4
VOL = 1220.5                # cubic angstrom, 4 copies of Li15Si4
ALPHA = (VOL / 16) / (5.431**3 / 8)
WANG_CAM = 10.2
RATIO = .10                # mg Li per mg Si in the nominal half cell


def plotted():
    return next(float(x["value"]) for x in records("reserve_readings")
                if x["observable"] == "capacity")


def shell_nm(diameter_um, fraction, expansion):
    """Exterior layer thickness after converting atom fraction fraction."""
    if not (diameter_um > 0 and 0 <= fraction <= 1 and expansion >= 1):
        raise ValueError("unphysical layer arguments")
    return 500*diameter_um*((1+(expansion-1)*fraction)**(1/3)-(1-fraction)**(1/3))


def fraction_limit(diameter_um, thickness_nm, expansion):
    if not thickness_nm >= 0:
        raise ValueError("negative thickness")
    lo, hi = 0., 1.
    if shell_nm(diameter_um, hi, expansion) <= thickness_nm:
        return hi
    for _ in range(65):
        mid = (lo+hi)/2
        if shell_nm(diameter_um, mid, expansion) < thickness_nm:
            lo = mid
        else:
            hi = mid
    return hi


def area_min(q, mg_si, nm, volume=VOL):
    """Minimum m²/g starting Si for a layer with Li atom density 60/VOL."""
    if min(q, mg_si, nm, volume) <= 0:
        raise ValueError("invalid area calculation")
    volume_m3 = q/F * NA * volume/60 * 1e-30
    return volume_m3 / (nm * 1e-9) / (mg_si / 1000)


def geometry():
    yield ("witness", "mg_Si", "mAh", "nu", "expansion", "d0_um", "nm",
           "atom_fraction_needed", "max_fraction", "max_mAh", "unassigned_mAh",
           "nm_needed", "max_d0_um", "min_subthreshold_mass_share", "min_m2_g_if_crystal")
    for key, m, q, nu, alpha in [
            ("text", 1.5, .57, 3.75, ALPHA),
            ("plot", 1.5, plotted(), 3.75, ALPHA),
            ("no_expansion", 1.5, plotted(), 3.75, 1.),
            ("generous", 1.65, .55, 4.4, 1.)]:
        specific = F*nu/(1000*SI)
        f = q/(m*specific)
        for d in (1, 3, 5):
            t = shell_nm(d, f, alpha)
            for h in (5, 6.5, 10):
                g = fraction_limit(d, h, alpha)
                cap = m*specific*g
                yield (key, m, q, nu, alpha, d, h, f, g, cap, max(0., q-cap), t,
                       d*h/t, max(0., (f-g)/(1-g)), area_min(q, m, h) if alpha == ALPHA else "")


def dose(qin, outward, release, use=.95, reserve=1.05, ratio=RATIO):
    """Minimum silicon, Li, total mass and total mass at fixed Li:Si."""
    if not (0 < release <= 1 and 0 < use <= 1 and 0 < ratio < CS/CL
            and qin > 0 and outward >= 0 and reserve > 0
            and all(map(isfinite, (qin, outward, release, use, reserve, ratio)))):
        raise ValueError("empty dose assumptions")
    inward = qin*reserve/use
    li = outward / (release*CL)
    si = (inward+li*CL)/CS
    fixed_si = max(inward/(CS-ratio*CL), li/ratio)
    return si, li, si+li, fixed_si*(1+ratio)


def windows():
    # Gross printed-load scenarios. 0.85 if anode mass counts both elements,
    # 0.935 if 0.85 is Si alone and another 10% by Si mass is Li.
    from sequence import scenarios
    yield ("case", "loading_mg_cm2", "in_mAh_cm2", "return_target_mAh_cm2", "release",
           "min_Li_mg_cm2", "max_Li_mg_cm2", "possible", "Li_at_1_to_10",
           "outward_at_1_to_10", "inward_ratio_at_1_to_10", "fixed_pass",
           "opt_total_mg_cm2", "fixed_total_mg_cm2")
    for name, q, d in scenarios():
        for m in (.85, .935):
            for release in (plotted()/(.15*CL), .9, .5):
                si, li, minimum, fixed = dose(q, d, release)
                upper = (m*CS-q*1.05/.95)/(CS+CL)
                l = m/11
                actual = l*release*CL
                room = .95*((m-l)*CS-l*CL)/q
                yield (name, m, q, d, release, li, upper, li <= upper, l, actual,
                       room, actual >= d and room >= 1.05, minimum, fixed)


def kim():
    """Transfer only a reserve target, with Kim input, discharge and other mass fixed."""
    from sequence import scenarios
    yield ("temperature_C", "max_in_mAh_cm2", "reserve_mode", "target_mAh_cm2", "use",
           "release", "opt_Si_mg_cm2", "opt_Li_mg_cm2", "min_mg_cm2", "min_1_to_10",
           "min_material_Wh_kg", "min_gain_to_tie_pct", "fixed_Wh_kg")
    frac = next(d/q for name, q, d in scenarios() if name == "central")
    for x in records("../consistency"):
        temp = int(x["temperature_C"])
        q = max(float(x["input_direct_high"]), float(x["input_from_return_high"]))
        old = 2.8 if temp == 25 else 3.2
        m = float(x["reported_material_mg_cm2"])
        energy = next(float(t["Wh_kg_stated"]) for t in records("../benchmark")
                      if t["stress"] == "0" and int(t["temperature_C"]) == temp)
        for label, f in (("zero", 0.), ("Wang_ratio", frac), ("quarter", .25)):
            for use in (.95, .85):
                for p in (.9, .5):
                    si, li, total, fixed = dose(q, q*f, p, use)
                    yield (temp, q, label, q*f, use, p, si, li, total, fixed,
                           energy*m/(m-old+total), 100*(total-old)/m, energy*m/(m-old+fixed))
