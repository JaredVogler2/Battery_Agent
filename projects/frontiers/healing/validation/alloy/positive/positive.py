"""Reconstruct positive discharge and assess the conditional F17 charge balance."""
from dataclasses import dataclass
from pathlib import Path
import csv
import io
from bisect import bisect_right

HERE = Path(__file__).resolve().parent


@dataclass(frozen=True)
class Axis:
    fig: int
    left: int
    right: int
    top: int
    base: int
    qmax: int
    charge: int
    end: int
    start: int
    cross_x: int
    cross_y: int
    table_d_tenths: int
    table_v_hundredths: int

    def q(self, x):
        return (x-self.left) * self.qmax / (self.right-self.left)

    def voltage(self, y):
        return 2 + 3*(self.base-y)/(self.base-self.top)

    @property
    def d(self):
        return self.table_d_tenths/10

    @property
    def c(self):
        return self.q(self.charge)


def calibration():
    with (HERE/"calibration.csv").open() as f:
        return [Axis(*map(int, row.values())) for row in csv.DictReader(f)]


def isotonic(values):
    """Least-squares nondecreasing ordinate in pixels."""
    groups = []
    for v in values:
        groups.append((v, 1))
        while len(groups) >= 2:
            s, i = groups[-2]
            t, j = groups[-1]
            if s*j <= t*i:
                break
            groups[-2:] = [(s+t, i+j)]
    return [s/i for s, i in groups for _ in range(i)]


def samples(c, smooth=True, use_table=True):
    with (HERE/"pixels.csv").open() as f:
        readings = [(int(row["x_px"]), float(row["median_y_px"]))
                    for row in csv.DictReader(f) if int(row["fig"]) == c.fig]
    xs, ys = zip(*readings)
    sy = isotonic([c.start, *ys, c.base]) if smooth else [c.start, *ys, c.base]
    scale = (c.d if use_table else c.q(c.end))/(c.end-c.left)
    return [((x-c.left)*scale, c.voltage(y)) for x, y in zip([c.left, *xs, c.end], sy)]


def interpolate(points, axis):
    x, y = zip(*points)
    for q in axis:
        if not (x[0]-1e-9 <= q <= x[-1]+1e-9):
            raise ValueError("Outside measured range")
        i = max(1, min(len(x)-1, bisect_right(x, q)))
        yield q, y[i-1] + (q-x[i-1])/(x[i]-x[i-1])*(y[i]-y[i-1])


def integrate(points):
    w = 0.0
    last = None
    for x, y in points:
        if last is not None:
            a, b = last
            if x <= a:
                raise ValueError("Expected ascending capacities")
            w += (x-a)*(y+b)/2
        last = x, y
        yield x, y, w


def profile(c):
    yield ("discharge_mAh_g", "positive_V_vs_Li", "integral_Wh_kg", "charge_mAh_g", "aligned_mAh_g")
    grid = [j/10 for j in range(0, c.table_d_tenths, 2)] + [c.d]
    for x, v, w in integrate(interpolate(samples(c), grid)):
        yield (f"{x:.1f}", f"{v:.7f}", f"{w:.7f}", f"{c.c:.7f}", f"{x-c.c:.7f}")


def text(rows):
    s = io.StringIO()
    csv.writer(s, lineterminator="\n").writerows(rows)
    return s.getvalue()


def voltage_band(points, dq, dv, vmin=2.0, vmax=4.8):
    """Enclose mean for nonincreasing traces passing within axis-aligned boxes.

    At q, a point definitely to the right gives a lower voltage bound,
    one definitely to the left gives an upper bound. Integrate step functions.
    """
    if dq < 0 or dv < 0 or vmin > vmax or len(points) < 2:
        raise ValueError("Invalid sensitivity")
    x, y = zip(*points)
    if any(a >= b for a,b in zip(x,x[1:])) or any(a < b for a,b in zip(y,y[1:])):
        raise ValueError("Expected monotone profile")
    lo = hi = 0.
    # The first definitely-later point minimizes horizontal displacement.
    a = x[0]
    for t, v in points:
        z = max(x[0], t-dq)
        lo += (z-a)*max(vmin, v-dv)
        a = z
    lo += (x[-1]-a)*vmin
    a = x[-1]
    for t, v in reversed(points):
        z = min(x[-1], t+dq)
        hi += (a-z)*min(vmax, v+dv)
        a = z
    hi += (a-x[0])*vmax
    return lo/(x[-1]-x[0]), hi/(x[-1]-x[0])


def at_voltage(points, voltage):
    """Capacity at a falling voltage crossing. Earliest sample on plateau."""
    if not points[-1][1] <= voltage <= points[0][1]:
        raise ValueError("Unsupported voltage")
    for (x,a),(z,b) in zip(points,points[1:]):
        if a >= voltage >= b:
            return x if a == b else x+(z-x)*(a-voltage)/(a-b)
    raise ValueError("No crossing")


def charge_voltage(axis, q):
    with (HERE/"charge_pixels.csv").open() as f:
        points = [(axis.q(int(row["x_px"])), axis.voltage(float(row["median_y_px"])))
                  for row in csv.DictReader(f)]
    return next(interpolate(points, [q]))[1]


def curves():
    yield ("fig","charge","D_axis","D_table","extra","V_table","V_trace","V_unsmoothed",
           "Wh_kg_trace","Wh_kg_table","Wh_kg_above_aligned_zero","V_at_aligned_zero",
           "Q_at_3V","Q_at_2p5V","Q_at_2p2V")
    for c in calibration():
        p = samples(c)
        w = list(integrate(p))[-1][-1]
        raw = list(integrate(samples(c, smooth=False)))[-1][-1]
        tab = c.table_v_hundredths/100
        v = next(interpolate(p,[c.c]))
        early_w = list(integrate([pt for pt in p if pt[0] < c.c] + [v]))[-1][-1]
        yield (c.fig,c.c,c.q(c.end),c.d,c.d-c.c,tab,w/c.d,raw/c.d,w,c.d*tab,
               w-early_w,v[1],*(at_voltage(p, t) for t in (3, 2.5, 2.2)))


def bands():
    yield ("fig","dq_mAh_g","dv_V","V_min","V_max","overlap_table_rounded")
    for c in calibration():
        p = samples(c)
        tab = c.table_v_hundredths/100
        for dq,dv in [(0.,0.),(1.,.015),(2.,.025),(3.,.04)]:
            lo,hi = voltage_band(p,dq,dv)
            yield (c.fig,dq,dv,lo,hi,int(lo <= tab+.005 and tab-.005 <= hi))


# Independent mass reconstruction. Capacities per gram of positive active.
LI, SI, NA, O = 6.94, 28.085, 22.98976928, 15.999
MN, NI, CO = 54.938044, 58.6934, 58.933194
METAL = .5*MN + .2*NI + .3*CO
F = 96485.33212/3.6  # mAh/mol
R = (5.4/1.816)/(18*1.5/1.762)
P = .44/(.44+.375)
ALLOY = .740
NEGATIVE_LI = P*ALLOY
ROOM = R*F*(3.75*(1-NEGATIVE_LI)/SI-NEGATIVE_LI/LI)
D = 237.


def mass(y=.7, metal=1., na=0., oxygen=2.):
    return LI*y + METAL*metal + NA*na + O*oxygen


UNIT = F/mass()


def intake(y=.7, metal=1., na=0., oxygen=2., active=1.):
    """Full octahedral model. Remaining sites after starting cations."""
    if min(y,metal,na) < 0 or not 0 < active <= 1 or oxygen < metal+na+y:
        raise ValueError("Inconsistent filling")
    return (oxygen-metal-na-y)*active*F/mass(y,metal,na,oxygen)


def critical(output=D, room=ROOM, na=0., oxygen=2., active=1.):
    """Maximum initial Li at fixed metal=1, or metal at fixed Li=.7."""
    k = (output-room)/(active*F)
    if k < 0 or na < 0:
        raise ValueError("Expected positive extra uptake and nonnegative Na")
    y = (oxygen-1-na-k*mass(0.,1.,na,oxygen))/(1+k*LI)
    metal = (oxygen-.7-na-k*mass(.7,0.,na,oxygen))/(1+k*METAL)
    return y, metal


def balance():
    c = calibration()[-1]
    qc = c.c
    nominal = D-intake()
    v = charge_voltage(c, ROOM)
    yield ("observable","value","unit")
    for k, n, unit in [
            ("dry_ratio", R, "g_minus_per_g_plus"),
            ("first_charge_room", ROOM, "mAh/g"),
            ("one_Li", UNIT, "mAh/g"),
            ("maximum_extra_oct_sites", intake(), "mAh/g"),
            ("nominal_charge_floor", nominal, "mAh/g"),
            ("excess_beyond_room", nominal-ROOM, "mAh/g"),
            ("terminal_y_no_other_sinks", .7+(D-ROOM)/UNIT, "Li/formula"),
            ("terminal_y_measured_analogue", .7+(c.d-qc)/UNIT, "Li/formula"),
            ("terminal_y_analogue_charge_only", .7+(D-qc)/UNIT, "Li/formula"),
            ("charge_if_analogue_net_held", D-(c.d-qc), "mAh/g"),
            ("terminal_y_analogue_composite_basis", .7+(c.d-qc)/(.85*UNIT), "Li/formula"),
            ("analogue_charge_less_room", qc-ROOM, "mAh/g"),
            ("analogue_discharge_V_at_charge", next(interpolate(samples(c), [qc]))[1], "V"),
            ("analogue_charge_V_at_room", v, "V"),
            ("terminal_minus_analogue_V", 4.8-v, "V"),
            ("equiv_series_resistance", (4.8-v)/.000105, "ohm"),
            ("dry_nominal_positive_current", .105*1000/(18*1.5/1.762), "mA/g"),
            ("TM_valence_no_other_sinks", 4-(.7+(D-ROOM)/UNIT), "formal_charge"),
            ("initial_Na_feed", 2*4.28/(2*NA+12.011+3*O)/(13.5/(METAL+12.011+3*O)), "Na/TM")]:
        yield k,n,unit


def chemistry():
    yield ("initial_Na","O","oxide_fraction","extra_ceiling_mAh_g","charge_floor_mAh_g",
           "gap_mAh_g","max_initial_Li_at_TM1","max_TM_at_Li0p7")
    for z,o,active in [(0.,2.,1.),(.01,2.,1.),(0.,1.98,1.),(0.,2.,.95),(.01,1.98,.95)]:
        q = intake(na=z,oxygen=o,active=active)
        yield z,o,active,q,D-q,D-q-ROOM,*critical(na=z,oxygen=o,active=active)


def scenarios():
    c = calibration()[-1]
    yield ("charge_assumption","charge_total","D","positive_net","positive_x_apparent",
           "min_negative_other","excess_over_oct_sites")
    for label, q,d in [("analogue",c.c,c.d),("Si_room_only",ROOM,D),
                       ("one_Li",D-intake(),D),("analogue_charge_low",150.,D),
                       ("analogue_charge",c.c,D),("analogue_charge_high",154.,D),
                       ("analogue_net",D-c.d+c.c,D)]:
        yield (label,q,d,d-q,.7+(d-q)/UNIT,
               "" if label=="analogue" else max(0.,q-ROOM),max(0.,d-q-intake()))


def sinks():
    """One formal Li3PS4-equivalent estimate per g positive, no phase assignment."""
    s,p = 32.06,30.973762
    mass_lps = 3*LI + p + 4*s
    mol = 2*min(.550/(2*LI+s)/3,.887/(2*p+5*s))
    frac = mol*mass_lps/(.550+.887+.285+.277)
    negative = .776*R*frac
    positive = .239/1.5*frac
    yield ("positive_extra_mAh_gLPS","negative_LPS_g_per_g_plus","need_negative_mAh_gplus",
           "need_mAh_gLPS","electrons_per_LPS","eight_e_share","scaled_218_mAh_gplus",
           "gap_after_218_mAh_gplus")
    for extra in (0.,86.,149.):
        need = D-intake()-ROOM+extra*positive
        electrons = need*mass_lps/(negative*F)
        yield (extra,negative,need,need/negative,electrons,electrons/8,
               218*negative,need-218*negative)


def transfer():
    """Apply a single *counterfactual* charge to the complete parent series."""
    c = calibration()[-1]
    yield ("alloy_pct","D","room_signed","charge_counterfactual","x_if_all_oxide",
           "x_min_C154","x_max_C150","min_non_Si_for_charge","gap_over_one_Li")
    with (HERE.parent/"table1.csv").open() as f:
        for row in csv.DictReader(f):
            pct = float(row["alloy_mass_pct"])
            d = float(row["discharge_mAh_g"])
            w = P*pct/100
            room = R*F*(3.75*(1-w)/SI-w/LI)
            yield (pct,d,room,c.c,.7+(d-c.c)/UNIT,.7+(d-154)/UNIT,.7+(d-150)/UNIT,
                   max(0.,c.c-room),max(0.,d-c.c-intake()))


def numeric(rows):
    return text(tuple(f"{n:.7f}" if isinstance(n,float) else n for n in row) for row in rows)


def outputs():
    return {"profile.csv": text(profile(calibration()[-1])),
            **{f"{fn.__name__}.csv": numeric(fn())
               for fn in (curves,bands,balance,chemistry,scenarios,sinks,transfer)}}


if __name__ == "__main__":
    for name,data in outputs().items():
        (HERE/name).write_text(data)
