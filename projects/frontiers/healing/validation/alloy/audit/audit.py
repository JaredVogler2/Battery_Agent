"""Independent first-cycle and measurement controls. Standard library only."""
from pathlib import Path
from itertools import product
from math import pi
import csv

ROOT = Path(__file__).resolve().parent
LI, SI = 6.94, 28.085
K = 96485.33212/3.6/LI


def load(file):
    with (ROOT/file).open() as f:
        for row in csv.DictReader(f):
            yield {k: v if k in ('case', 'label') else float(v) for k, v in row.items()}


def envelope(fn, *centers_and_radii):
    points = product(*[(x-e, x+e) for x, e in centers_and_radii])
    vals = [fn(*p) for p in points]
    return min(vals), max(vals)


def axis(row, branch):
    z = row[branch+'_zero']
    x = row[branch+'_x']
    end = row[branch+'_250']
    def calc(x, z, end):
        return 250*(x-z)/(end-z)
    low, high = envelope(calc, (x,3), (z,1), (end,1))
    return low, calc(x,z,end), high


def abe():
    records = []
    arithmetic = []
    for t, r in zip(load('abe.csv'), load('abe_markers.csv'), strict=True):
        assert t['case'] == r['case']
        tag = r['case']
        pre, ca, cc, table = (t[k] for k in ('pre_mAh', 'Ca_mAh', 'Cc_mAh', 'Max_table_mAh'))
        epre = .005 if pre else 0
        eq = ca/.733-pre
        bounds = ((ca,.005), (pre,epre), (table,.005))
        implied = envelope(lambda ca,p,m: ca/(m+p), *bounds)
        error = envelope(lambda ca,p,m,ce: m+p-ca/ce, *bounds, (.733,.0005))
        arithmetic.append(dict(case=tag, equation_mAh=eq, printed_mAh=table, mismatch_mAh=table-eq,
                               mismatch_low_mAh=error[0], mismatch_high_mAh=error[1],
                               implied_CE_pct=100*ca/(pre+table),
                               CE_low_pct=100*implied[0], CE_high_pct=100*implied[1]))
        qmin, q, qmax = axis(r, 'charge')
        dmin, d, dmax = axis(r, 'discharge')
        # First-cycle input uses the positive active mass from the 150 mAh/g
        # design capacity. No assumption that actual charge equals design.
        incoming = q*cc/150
        incoming_min = qmin*(cc-.005)/150
        delivered = d*cc/150
        total = incoming+pre
        # Use Fig. 1a directly as a separate comparator to Equation (2).
        first = 900*(432-70)/(516-70)
        first_hi = envelope(lambda x,z,r: 900*(x-z)/(r-z), (432,6),(70,1),(516,1))[1]
        m_a = ca/530
        combined = total/m_a
        combined_low = (incoming_min+pre-epre)*530/(ca+.005)
        # Independent 15 mm disk conversion from the reported areal loadings.
        disk = pi * .75**2
        other = (pre+q*t['Lc_mg_cm2']*disk/1000)*1000/(t['La_mg_cm2']*disk)
        records.append(dict(case=tag, charge_mAh_gC=q, discharge_mAh_gC=d, charge_low=qmin,
                            charge_high=qmax, discharge_low=dmin, discharge_high=dmax,
                            ICE_pct=100*d/q, bar_pct=100*(1068-r['ice_y'])/(1068-755),
                            charge_mAh=incoming, discharge_mAh=delivered,
                            remaining_table_mAh=table, demand_excess_mAh=incoming-table,
                            excess_floor_mAh=incoming_min-(table+.005),
                            total_supplied_mAh_gA=combined, via_area_mAh_gA=other,
                            supplied_floor_mAh_gA=combined_low, first_half_mAh_gA=first,
                            first_half_high=first_hi, over_half_floor_mAh_gA=combined_low-first_hi,
                            pre_input_mAh_gC=pre*150/cc, pre_low=(pre-epre)*150/(cc+.005),
                            pre_high=(pre+epre)*150/(cc-.005)))
    intervals = []
    for a, b in zip(records, records[1:]):
        pre = b['pre_input_mAh_gC'] - a['pre_input_mAh_gC']
        q = b['charge_mAh_gC'] - a['charge_mAh_gC']
        d = b['discharge_mAh_gC'] - a['discharge_mAh_gC']
        intervals.append(dict(start=a['case'], end=b['case'], delta_pre=pre,
                              delta_charge=q, delta_discharge=d,
                              delta_unreturned=pre+q-d,
                              discharge_minus_pre=d-pre,
                              adverse_discharge_minus_pre=b['discharge_high']-a['discharge_low']
                              -(b['pre_low']-a['pre_high'])))
    return dict(abe_first=records, abe_equation=arithmetic, abe_changes=intervals)


def voltages():
    for r in load('ham_markers.csv'):
        # Voltages increase upward. Independent ±2 y pixels per curve and
        # ±1 pixel on each calibrated tick. Origin cancels from differences.
        lo = (r['black_low_y'] - r['pink_high_y'] - 4)*2.5/482
        hi = (r['black_high_y'] - r['pink_low_y'] + 4)*2.5/478
        yield dict(Si_fraction=r['normalized_Si'], horizontal_error_pct=r['scale_error_pct'],
                   low_shift_mV=1000*lo, high_shift_mV=1000*hi)


def ohmic():
    # Figure 3a labels refer to separate Si/SLMP specimens. Extrapolate
    # neither the labels nor the apparent film thicknesses to the patent.
    for x, y, sigma in [(0,433,.00025),(.25,294,.022),(1,187,.43),(2,165,18)]:
        def j(y, a, b):
            return 10**(2-6*(y-a)/(b-a))
        dens = j(y,22,441)
        high = envelope(j, (y,3), (22,1), (441,1))[1]
        yield dict(x=x, y=y, sigma_S_cm=sigma, density_mA_cm2=dens,
                   implied_cm_50mV=50*sigma/dens, implied_cm_100mV=100*sigma/dens,
                   implied_floor_cm_50mV=50*sigma/high, cm_if_axis_A_50mV=.05*sigma/dens)


def x_from_feed(f, w):
    return f*w*SI/((1-f*w)*LI)


def ham_ice(x):
    if not 0 <= x <= 1:
        raise ValueError('Only interpolating the first two Ham intervals')
    return .783+.138*x/.25 if x <= .25 else .921+.036*(x-.25)/.75


def patent():
    base, a, b = list(load('../table1.csv'))[:3]
    d0, d1, d2 = (v['discharge_mAh_g'] for v in (base,a,b))
    f1, f2 = (v['alloy_mass_pct']/100 for v in (a,b))
    mappings, paths = [], []
    for name, w in [('named', 3.75*LI/(SI+3.75*LI)), ('retained', .44/.815)]:
        x1, x2 = x_from_feed(f1,w), x_from_feed(f2,w)
        e1, e2 = ham_ice(x1), ham_ice(x2)
        # If return/input at fixed state of other controls is concave in x
        # with a nonnegative intercept, its growth factor is at most x2/x1.
        ro = (d2/d1)/(x2/x1)
        worst = (d2-.5)/(d1+.5)*x_from_feed(f1-.0005,w)/x_from_feed(f2+.0005,w)
        # Common first charge through the no-alloy and 11.8% tests tightens it.
        ed = d1+(d1-d0)*(x2-x1)/x1
        mappings.append(dict(path=name, x_11p8=x1, x_12p5=x2, ham_eta_first=e1,
                             ham_eta_second=e2, fixed_input_ham_delta=d1*(e2/e1-1),
                             ham_required_input_ratio=d2/d1*e1/e2,
                             concave_required_input_ratio=ro, under_rounding=worst,
                             fixed_input_early_concave_ceiling=ed,
                             if_first_two_inputs_equal=d2/ed))
        # Counterexample for the first three rows, no claim for later rows.
        # Constant total losses, dry active masses, initial stored charge
        # varies. Enforce mass conservation and a finite Si ceiling.
        pos, neg = 18*1.5/1.762, 5.4/1.816
        for f, d in [(0,d0),(f1,d1),(f2,d2)]:
            preload = w*f*K*neg/pos
            incoming = d-preload+20
            limit = (1-f*w)*3.75*LI/SI*K*neg/pos
            paths.append(dict(path=name, f_pct=f*100, preload_mAh_gC=preload,
                              positive_input_mAh_gC=incoming, loss_mAh_gC=20,
                              stored_before_loss_mAh_gC=preload+incoming,
                              Si_limit_mAh_gC=limit, output_mAh_gC=d,
                              equivalent_h_at_max_current=incoming*pos/1000/.105))
    return dict(transfer=mappings, varying_input=paths)


def catholyte():
    """Scale an independently measured electrolyte response to the patent.

    Amounts are per gram of nominal positive active material. This scenario
    is not a bound on other electrolyte reactions or on another material.
    """
    # Formal stoichiometry of the feed. Do not identify the actual phase.
    sulfur, phosphorus = 32.06, 30.973762
    salt = .550 + .887 + .285 + .277
    constituents = min(.550/(2*LI+sulfur)/3, .887/(2*phosphorus+5*sulfur))
    formula_mass = 3*LI+phosphorus+4*sulfur
    fraction = (2*constituents*formula_mass)/salt
    mass = fraction*.239/1.5
    unit = mass*96485.33212/3.6/formula_mass
    halide = (.285/(LI+126.90447)+.277/(LI+79.904))/salt*.239/1.5*96485.33212/3.6
    # At the positive, the empirical 149 mAh/g is approximately
    # the single-electron oxidation of an isolated Li3PS4 unit.
    candidates = [
        ('CV_positive', mass*86),
        ('step_positive', mass*149),
        ('one_e_per_formula', unit),
        ('step_tail_only', mass*149*.04),
        ('all_positive_SE_as_LPS', .239/1.5*149),
        ('halide_one_e_only', halide),
        ('one_e_formula_plus_one_e_halides', unit+halide)]
    a,b = list(load('../table1.csv'))[1:3]
    d1, d2 = a['discharge_mAh_g'], b['discharge_mAh_g']
    df = (b['alloy_mass_pct']-a['alloy_mass_pct'])/100
    for state, r in [('dry',5.4/1.816/(18*1.5/1.762)),
                     ('both_wet',5.4/3.516/(18*1.5/2.562)),
                     ('high',5.4/1.816/(18*1.5/2.562)),
                     ('low',5.4/3.516/(18*1.5/1.762))]:
        for name, w in [('named', 3.75*LI/(SI+3.75*LI)), ('retained', .44/.815)]:
            delta = K*w*r*df
            gap = d2-d1-delta
            for control, supply in candidates:
                yield dict(loading=state, path=name, control=control,
                           formal_LPS_g_per_g_SE=fraction, LPS_g_per_gC=mass,
                           extra_stock=delta, residual_mAh_gC=gap,
                           scenario_mAh_gC=supply, needed_share=gap/supply,
                           need_mAh_gLPS=gap/mass,
                           full_access_shortfall=max(0,gap-supply),
                           at_80pct_return_shortfall=max(0,gap-.8*supply))


def generate(folder):
    tables = dict(**abe(), **patent(), electrolyte=list(catholyte()), voltage=list(voltages()), conductivity=list(ohmic()))
    for fname, data in tables.items():
        with (Path(folder)/(fname+'.csv')).open('w', newline='') as f:
            w = csv.DictWriter(f, fieldnames=list(data[0]), lineterminator='\n')
            w.writeheader()
            for row in data:
                w.writerow({k:f'{v:.6f}' if isinstance(v,float) else v for k,v in row.items()})


if __name__ == '__main__':
    generate(ROOT)
