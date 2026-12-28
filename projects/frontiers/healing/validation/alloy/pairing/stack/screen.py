"""F17. Terminal windows, mass incl pressure hardware and loading limits.

Standard-library replay uses only the committed aggregates. All stack arithmetic
uses mg, cm², mAh and mWh unless a variable explicitly carries other units.
"""
import argparse
import csv
from dataclasses import dataclass, replace
import sys
from published import HERE, window, check

sys.path.insert(0, str(HERE.parent / "pressure"))
import pressure as mechanics

VAL = HERE.parents[2]
OVER = 10.2*5.2/50.
FOIL = 15*2.6989/20 + 23/44*6*8.96*OVER/10
AREAL = 2200            # cm² per pouch
K = .999*3.75*96485.33212/3.6/28.085/1000  # mAh/mg composite


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def kim_curve(temp, stress=0):
    """Figs. 3a/4a. Terminal-window extension of validation/transfer.py."""
    x, w, unit, y, h = {25: (107, 447, 12, 408, 325),
                        50: (108, 464, 14, 392, 356)}[temp]
    rows = [r for r in read(VAL/"kim.csv") if int(r["temp_C"]) == temp]
    pts = []
    for i, r in enumerate(rows):
        q = max(0., (int(r["discharge_x"])-x+4*stress)*unit/(w-2*stress))
        v = 2+max(0., y-float(r["discharge_y"])+5*stress)*2.5/(h-2*stress)
        if not i:
            q = 0.
            if stress > 0:
                v = 4.5
        pts.append((q, v if i+1 < len(rows) else 2.))
    return pts


def kim_profile(temp, floor, stress=0):
    E, Q, q, e, low, high = window(kim_curve(temp, stress), floor)
    return Q, q, (low if stress < 0 else high if stress > 0 else e)


def kim_tail(temp, stress=0):
    """Longer 25 °C record or twentieth 50 °C discharge. No voltages."""
    points = read(VAL/"kim_markers.csv")
    ys = [float(r["row"]) for r in points if r["row"] and r["panel"] ==
          ("3b" if temp == 25 else "4b")]
    if temp == 25:
        # Give this arm its *best* median column over all 500 nominal cycles.
        return (428-min(ys)+5*stress)*6/(356-2*stress)
    return (397-ys[-1]+5*stress)*14/(338-2*stress)


def need(temp):
    r, = [r for r in read(VAL/"consistency.csv") if int(r["temperature_C"]) == temp]
    q = max(float(r["input_direct_high"]), float(r["input_from_return_high"]))
    return q*1.05/(K*.95)


@dataclass(frozen=True)
class Stack:
    pos: float  # composite
    neg: float
    sep: float
    layer_um: float
    minimum_mpa: float
    overhead: float = .10
    shared: int = 40
    stroke_fraction: float = .01
    pressure_reserve_g: float = 5.

    @property
    def dry(self):
        return self.pos+OVER*(self.neg+self.sep)+FOIL

    @property
    def height(self):
        # Use Lee areal thickness per composite mass for extrapolations.
        return .2+.001*(44*(120*self.pos/31.4 + 15*self.neg/2 + self.layer_um)
                         + 22*15+23*6)

    def hardware(self):
        """g per pouch. Primary screen and conditional axial-only floor."""
        p, n, h = self.minimum_mpa, self.shared, self.height
        if p == 0:
            return 0.
        if p > 5:
            # Axial benchmark only at Kim pressure, no extrapolated thin strips.
            return mechanics.rods(p, mechanics.OUT, h)
        peak = 1.2*p
        t = mechanics.strip(peak)[0]
        stroke = self.stroke_fraction*h
        gap, gas = mechanics.gas(p, stroke)
        plates = 2*mechanics.OUT*t*mechanics.RHO_C/n
        ties = mechanics.rods(peak, mechanics.OUT, h+gap+2*t/n)
        return plates + 1.2*ties + gas + self.pressure_reserve_g

    @property
    def all_in(self):
        return (self.dry+1000*self.hardware()/AREAL)/(1-self.overhead)

    def heavier(self, factor):
        return replace(self, pos=self.pos*factor, neg=self.neg*factor)

    def density(self, energy):
        return 1000*energy/self.all_in

    def allowance(self, energy, target=300):
        # g per pouch available for *all* pressure parts.
        return ((1-self.overhead)*1000*energy/target-self.dry)*AREAL/1000


def kim_stack(temp, option):
    pos, n, sep = {25: (56.2, 2.8, 21.2), 50: (63.3, 3.2, 19.4)}[temp]
    if option == "stock_axial":
        return Stack(pos, n, sep, 90, 30)
    if option == "no_frame":
        return Stack(pos, n, sep, 90, 0)
    if option == "added_axial":
        return Stack(pos, need(temp), sep, 90, 30)
    if option == "thin5":
        return Stack(pos, need(temp), 8.2, 50, 5)
    if option == "stroke5":
        return Stack(pos, need(temp), 8.2, 50, 5, stroke_fraction=.05)
    if option == "thin5_double":
        return Stack(pos, need(temp), 8.2, 50, 5, shared=20)
    if option == "original5":
        return Stack(pos, need(temp), sep, 90, 5)
    raise ValueError(option)


def projections():
    yield ("C", "model", "terminal_V", "positive_mg", "negative_mg", "separator_mg",
           "height_mm", "dry_mg_cm2", "pressure_g_pouch", "mass_mg_cm2", "Q_window",
           "mWh_cm2", "Wh_kg", "Wh_kg_low", "Wh_kg_high", "max_frame_g_pouch_300",
           "energy_fraction_needed_300", "tail_Q", "tail_Q_high", "tail_Veff_min250",
           "tail_Veff_min300", "tail_ceiling_4p3V_high", "tail_if_first_shape_Whkg")
    for temp in (25, 50):
        for V in (2., 3., 3.2):
            _, _, low = kim_profile(temp, V, -1)
            Q, q, E = kim_profile(temp, V)
            _, _, high = kim_profile(temp, V, 1)
            later = kim_tail(temp)
            upper = kim_tail(temp, 1)
            for case in ("stock_axial", "no_frame", "added_axial", "original5", "thin5",
                         "stroke5", "thin5_double"):
                m = kim_stack(temp, case)
                yield (temp, case, V, m.pos, m.neg, m.sep, m.height, m.dry,
                       m.hardware(), m.all_in, q, E, m.density(E), m.density(low),
                       m.density(high), m.allowance(E), 300/m.density(E), later, upper,
                       m.all_in*.25/later, m.all_in*.30/later, m.density(upper*4.3),
                       m.density(E*later/Q))


def threshold(s, energy, target):
    """Same active-specific performance at all loadings, same N/P and film."""
    variable = s.heavier(2).all_in-s.all_in
    fixed = s.all_in-variable
    margin = 1000*energy-target*variable
    return (1000*energy/variable, target*fixed/margin if margin > 0 else None)


def loading():
    yield ("cycle", "terminal_V", "CAM_mg", "q_window_mAh_cm2", "E_window_mWh_cm2",
           "height_mm", "dry_mg_cm2", "pressure_g_pouch", "total_mg_cm2",
           "Wh_kg", "low_step_Wh_kg", "high_step_Wh_kg", "total_frame_budget_g_250",
           "scale_limit_Wh_kg", "min_CAM_mg_250", "min_CAM_mg_300",
           "limit_without_frame_Wh_kg", "limit_optimistic_Wh_kg",
           "CAM_gain_needed_300_at_45", "CAM_gain_needed_300_at_50",
           "retention_vs_activation_3V", "retention_vs_activation_2V")
    rows = [r for r in read(HERE/"pouch.csv") if r["arm"] == "co"]
    base = {float(r["terminal_V"]): float(r["window_Wh_kg_CAM"]) for r in rows
            if r["cycle"] == "0"}
    full0 = next(float(r["Wh_kg_CAM"]) for r in rows if r["cycle"] == "0")
    s = Stack(31.4, 2., 8.2, 50., 5.)
    def cam(factor):
        return factor*25 if factor is not None else ""
    for row in sorted(rows, key=lambda r: (int(r["cycle"]), float(r["terminal_V"]))):
        k, V = int(row["cycle"]), float(row["terminal_V"])
        E, e, q, lo, hi = [float(row[key])*.025 for key in (
            "Wh_kg_CAM", "window_Wh_kg_CAM", "window_mAh_g_CAM", "low_step", "high_step")]
        limit, min_250 = threshold(s, e, 250)
        _, min_300 = threshold(s, e, 300)
        bare = replace(s, minimum_mpa=0)
        # Optimistic stress. Upper step +1% energy and 1% less electrode mass.
        favorable = 1000*hi*1.01*.9/(.99*(s.pos+s.neg*OVER))
        yield (k, V, 25., q, e, s.height, s.dry, s.hardware(), s.all_in,
               s.density(e), s.density(lo), s.density(hi), s.allowance(e, 250),
               limit, cam(min_250), cam(min_300), threshold(bare, e, 300)[0],
               favorable, 300/s.heavier(1.8).density(1.8*e)-1,
               300/s.heavier(2).density(2*e)-1,
               1000*e/(25*base[3.]) if V == 3 else "", 1000*E/(25*full0))


def controls():
    yield ("cycle", "terminal_V", "co_over_free_reported_Whkg",
           "co_over_free_active_Whkg", "implied_CAM_fraction_ratio",
           "co_over_free_active_window", "retained_ratio_45_vs_25_mg",
           "Kim25_best_upper_no_frame", "Lee5_low_step_Whkg", "Lee_margin_Whkg",
           "max_extra_pressure_g_to_tie")
    rows = read(HERE/"pouch.csv")
    best = kim_stack(25, "no_frame").density(kim_tail(25, 1)*4.3)
    s = Stack(31.4, 2., 8.2, 50., 5.)
    for k in (1, 3, 5, 10, 30):
        for V in (2., 3., 3.2):
            co, free = [r for r in rows if int(r["cycle"]) == k and float(r["terminal_V"]) == V]
            def gain(key):
                return float(co[key])/float(free[key])
            value = s.density(.025*float(co["low_step"]))
            yield (k, V, gain("reported_full_Wh_kg_stack"), gain("Wh_kg_CAM"),
                   gain("CAM_fraction_by_energy"), gain("window_Wh_kg_CAM"),
                   (1000*kim_tail(25, 1)/45)/float(co["window_mAh_g_CAM"]), best, value, value-best,
                   (value/best-1)*s.all_in*.9*AREAL/1000)


def sizing():
    """Active-mass normalization. Optimistic limits even with no separator."""
    rows = [r for r in read(HERE/"pouch.csv") if r["arm"] == "co"]
    # S32a 190.64 mAh/g and CE 78.67% yield the activation input.
    qin = 190.64/.7867
    minimum = 1.05*qin/(1000*K*.95)
    yield ("cycle", "terminal_V", "input_mAh_g", "Si_g_gCAM_required",
           "nominal_2mg_input_ratio", "implied_area_2mg_input_ratio",
           "Whkg_both_electrodes_only", "Whkg_1pct_upper_electrodes",
           "Whkg_80_minimum_Si_only", "Whkg_90_minimum_Si_10pct",
           "positive_active_fraction_for_300", "max_other_mg_25mgCAM",
           "max_other_mg_25mgCAM_250")
    for r in rows:
        e, hi = float(r["window_Wh_kg_CAM"]), float(r["high_step"])
        cam_hi = float(r["first29_CAM_mg_high"])/(2.22*1.27)
        denominator = 31.4+2.
        yield (int(r["cycle"]), float(r["terminal_V"]), qin, minimum,
               2*K*.95/(.025*qin), 2*K*.95/(cam_hi*qin*.001),
               e*25/denominator, hi*25*1.01/(denominator*.99),
               e/(1/.8+minimum), e*.9/(1/.9+minimum),
               1/(.90*e/300-minimum),
               e*25/300-denominator, e*25/250-denominator)


def pressure_free():
    yield ("baseline_nominal_V", "implied_mass_g", "charge_basis", "Ah", "Veff_250",
           "Veff_300", "mass_ceiling_300_at_3p6_g", "Whkg_at_3p6",
           "Whkg_at_transferred_3V_control", "Whkg_at_ceiling4p3")
    panel, = [r for r in read(HERE/"gel.csv")
              if r["panel"] == "5c" and r["baseline"] == "LE_pressure"]
    trace, = [r for r in read(HERE/"timing.csv") if r["electrolyte"] == "Upy-QSE"]
    for V in (3.6, 3.7, 3.8):
        mass = 1000*V*3.44/346.3
        for name, charge in (("average400", float(panel["Upy_Ah"])/400),
                             ("cycle400", float(panel["Upy_last_Ah"]))):
            yield (V, mass, name, charge, .25*mass/charge, .3*mass/charge,
                   charge*3.6/.30, 3600*charge/mass,
                   1000*float(trace["V_eff_3"])*charge/mass, 4300*charge/mass)


def cropped(temp, floor, stress=0, rise=.05):
    """Upper Wh under a pointwise voltage cap at equal absolute charge."""
    q = kim_tail(temp, stress)
    points = kim_curve(temp, stress)
    if q >= points[-1][0]:
        raise ValueError("Cannot crop to this charge")
    return sum((min(b,q)-min(a,q))*min(4.3, u+rise)
               for (a, u), (b, v) in zip(points, points[1:]) if u+rise >= floor)


def kim_limits():
    yield ("temp_C", "terminal_V", "plot_stress", "rise_V", "max_mWh_cm2", "thin5_Whkg",
           "stroke5_Whkg", "thin5_double_Whkg", "frame_g_pouch_300", "max_stroke_for300_pct")
    for temp in (25, 50):
        s = kim_stack(temp, "thin5")
        alt = kim_stack(temp, "stroke5")
        for f in (3., 3.2):
            for stress in (0, 1):
                for rise in (0., .05):
                    e = cropped(temp, f, stress, rise)
                    lim = 1+4*(s.allowance(e)-s.hardware())/(alt.hardware()-s.hardware())
                    yield (temp, f, stress, rise, e, s.density(e), alt.density(e),
                           kim_stack(temp, "thin5_double").density(e), s.allowance(e),
                           lim if lim>=0 else "")


def gel_inventory():
    """Liu, Tables S1 and Methods. Explicit hypothetical full masses."""
    yield ("positive_mAh_g", "fill_retained", "positive_composite_g", "negative_composite_g",
           "separator_g", "collectors_g", "fill_g", "carried_g", "floor_V",
           "first_Whkg", "first_upper_Whkg", "cycle400_upper50mV_Whkg",
           "average400_upper50mV_Whkg", "mass_margin_first_300_g",
           "mass_margin_last_upper50_300_g", "mass_margin_last_upper50_250_g")
    area = 3440/6.73
    separator = area*.002*.90*.55
    foils = area*(15*2.6989+6*8.96)*1e-4/2
    neg = 3440*1.1/(.95*900)
    rows = read(HERE/"gel_window.csv")
    for specific in (190, 210, 230):
        pos = 3440/(.95*specific)
        for keep in (1., .75):
            fill = 3.44*2.5*keep
            m = (pos+neg+separator+foils+fill)/.90
            for f in (2.5, 3., 3.2):
                average, last = (r for r in rows if float(r["floor_V"]) == f)
                e0 = float(last["first_Wh"])
                ceiling = float(last["upper_50mV_Wh"])
                yield (specific, keep, pos, neg, separator, foils, fill, m, f, e0*1000/m,
                       float(last["first_high"])*1000/m, ceiling*1000/m,
                       float(average["upper_50mV_Wh"])*1000/m, e0/.30-m,
                       ceiling/.30-m, ceiling/.25-m)


def outputs():
    return {"projections": projections(), "loading": loading(),
            "controls": controls(), "sizing": sizing(), "pressure_free": pressure_free(), "gel_inventory": gel_inventory(),
            "kim_limits": kim_limits()}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write", action="store_true")
    check(outputs(), cli.parse_args().write)
