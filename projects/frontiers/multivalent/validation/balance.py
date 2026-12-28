"""F18. Ion accounting on paired electrode specimens. No network access."""

import argparse
import csv
from io import StringIO
from itertools import product
from pathlib import Path

import numpy as np
from scipy.optimize import linprog

from pulse import read_examples


ROOT = Path(__file__).resolve().parent
F = 96485.33212  # C/mol
TIS2 = 47.867 + 2*32.06
Q1 = F/(3.6*TIS2)  # mAh/g per electron on initial TiS2
V2O5 = 181.878
with (ROOT / 'observations.csv').open() as f:
    DATA = {r['key']: float(r['value']) for r in csv.DictReader(f)}


def branches(turn=False):
    """The two time scales meet at stage 3. Do not read across the break."""
    y = lambda name: DATA['Y_' + name + '_pt']
    label = 'turn' if turn else 'stage'
    slow = 80/(y('tick0') - y('tick80')) * DATA['Ydis_mA_g']
    fast = 25/(y('tick110') - y('tick135')) * DATA['Ychg_mA_g']
    return {'0-3': slow*(y('stage0') - y(label+'3')),
            '2-3': slow*(y('stage2') - y(label+'3')),
            '3-4': fast*(y(label+'3') - y(label+'4'))}


def endpoints(j):
    if j == 0:
        return 0., 0.
    mg = DATA[f'Y{j}_Mg_per_Ti']
    return mg, mg / DATA[f'Y{j}_Mg_per_Cl']


def chloride_balance():
    for step, q in branches().items():
        # Use reduction end minus start (or end of charge).
        end = 4 if step == '3-4' else int(step[0])
        mg, cl = np.subtract(endpoints(3), endpoints(end))
        py = DATA['Y3_PY_per_Ti'] if end == 0 else 0.
        for name, electrons in [('two_per_Mg', 2*mg), ('one_per_Mg', mg),
                                ('Mg_and_Cl', 2*mg-cl)]:
            inferred = (electrons+py)*Q1
            yield dict(branch=step, model=name, delta_Mg_Ti=mg, delta_Cl_Ti=cl,
                       assumed_delta_PY_Ti=py, electrical_mAh_g=q,
                       turning_points_mAh_g=branches(True)[step], assay_mAh_g=inferred,
                       difference_mAh_g=inferred-q, relative_error=inferred/q-1,
                       within_ten_percent=abs(inferred/q-1) <= .10)


def yoo_sensitivity():
    """Adversarial boxes, with separate errors on reported ratios or atomic amounts."""
    c = branches()['3-4']
    for u in (0., .02, .05, .10):
        for model in ('Mg_and_Cl_per_Ti', 'Mg_per_Ti_and_Mg_per_Cl'):
            samples = []
            for m, n, p, r in product([1-u, 1+u], repeat=4):
                md, cd = endpoints(3)
                mc, cc = endpoints(4)
                if model == 'Mg_per_Ti_and_Mg_per_Cl':
                    n, r = m/n, p/r
                samples.append(Q1*(2*(md*m-mc*p) - (cd*n-cc*r)))
            yield dict(varied=model, error_fraction=u, min_mAh_g=min(samples),
                       max_mAh_g=max(samples), electrical_mAh_g=c,
                       all_within_ten_percent=min(samples) >= .9*c and max(samples) <= 1.1*c)
    md, _ = endpoints(3)
    for mm, ratio, py in [(md, DATA['Y3_Mg_per_Cl'], DATA['Y3_PY_per_Ti']),
                          (1.10, 1.20, .22)]:
        # All Cl assigned to AlPh2Cl2- gives minimum anion debit per Cl.
        qmax = Q1*(2*mm-.5*mm/ratio+py)
        q = branches()['0-3']
        yield dict(varied=f'activation_ceiling_Mg{mm}_ratio{ratio}_PY{py}',
                   error_fraction='', min_mAh_g='', max_mAh_g=qmax,
                   electrical_mAh_g=q, all_within_ten_percent='')


def carrier_bounds(model, mg_error=0., ratio_error=0., charge_error=0., cap_d=None):
    """Sharp interval for the fraction of charge assigned to MgCl+ under stated model.

    Variables in each state per electron: Mg2+, MgCl+, APC, PYCl, MgCl2.
    Last variable t = 1/(actual electrons per Ti). All original atom amounts
    are recovered by dividing by t. Bounds permit correlated Cl/Ti errors.
    """
    if model not in ('none', 'MgCl2', 'stock', 'APC_PY', 'no_PY_salt', 'free'):
        raise ValueError(model)
    if any(not 0 <= u < 1 for u in (mg_error, ratio_error, charge_error)):
        raise ValueError('error outside [0,1)')
    v = np.eye(11)
    t = v[-1]
    e = branches()['3-4']/Q1
    bounds = [(0, None)]*10 + [(1/(e*(1+charge_error)), 1/(e*(1-charge_error)))]
    dx, dy = v[0]-v[5], v[1]-v[6]
    equalities = [2*dx + dy]
    rhs = [1.]
    le = [-dx, -dy]
    for offset, j in ((0, 3), (5, 4)):
        x, y, a, p, s = v[offset:offset+5]
        nuisance = {'none': [a,p,s], 'MgCl2': [a,p], 'stock': [p-.8*a,s],
                    'APC_PY': [s], 'no_PY_salt': [p], 'free': []}[model]
        equalities += nuisance
        rhs += [0.]*len(nuisance)
        mg = x+y+2*a+s
        cl = y+5*a+p+2*s
        m = DATA[f'Y{j}_Mg_per_Ti']
        r = DATA[f'Y{j}_Mg_per_Cl']
        le += [mg-(1+mg_error)*m*t, (1-mg_error)*m*t-mg,
               mg-r*(1+ratio_error)*cl, r*(1-ratio_error)*cl-mg]
        if j == 3 and cap_d is not None:
            le.append(2*a+s-cap_d*t)
    out = []
    for obj in (dy, -dy):
        sol = linprog(obj, A_eq=equalities, b_eq=rhs, A_ub=le,
                      b_ub=np.zeros(len(le)), bounds=bounds, method='highs')
        if sol.status == 2:
            return []
        if not sol.success:
            raise RuntimeError(sol.message)
        out.append((float(dy@sol.x), sol.x[:-1]/sol.x[-1]))
    return out


def identical_totals():
    """Two exact explanations, even fixing assumed Al and organic amounts."""
    e = branches()['3-4']/Q1
    d, cl_d = endpoints(3)
    c, cl_c = endpoints(4)
    a = .02  # hypothetical same APC/Ti in both specimens
    pd = e - 2*(d-c) + cl_d-cl_c
    for label, share in [('no_transfer', 0.), ('large_transfer', 1.)]:
        dy = (cl_d-5*a-pd)*share
        for state, m, cl, p, y in [('D',d,cl_d,pd,dy), ('C',c,cl_c,0.,0.)]:
            s = (cl-5*a-p-y)/2
            x = m-y-2*a-s
            yield dict(case=label, state=state, Mg2=x, MgCl=y, APC=a, PYCl=p, MgCl2=s,
                       total_Mg=x+y+2*a+s, total_Cl=y+5*a+p+2*s,
                       stored_e=2*x+y, branch_e=e, MgCl_fraction=dy/e)


def intervals():
    scenarios = [('central', 0., 0., 0.), ('charge_gate', 0., 0., .10),
                 ('tight', .02, .05, .01), ('broad', .10, .10, .05)]
    for name, m, r, e in scenarios:
        for model, cap in [('none', None), ('MgCl2', None), ('stock', None),
                           ('APC_PY', None), ('no_PY_salt', None), ('no_PY_salt', .04/.9+.01),
                           ('free', None), ('free', .04/.9+.01)]:
            results = carrier_bounds(model, m, r, e, cap)
            for bound, record in zip(('min', 'max'), results or [(None, [None]*10)]):
                val, amounts = record
                item = dict(scenario=name, residual=model, Mg_rel=m, MgCl_ratio_rel=r,
                            e_rel=e, max_residual_Mg_D_Ti=cap, feasible=bool(results),
                            bound=bound if results else '', MgCl_charge_fraction=val)
                for state, row in zip(('D', 'C'), (amounts[:5], amounts[5:])):
                    for species, n in zip(('Mg2', 'MgCl', 'APC', 'PYCl', 'MgCl2'), row):
                        item[f'{state}_{species}_per_Ti'] = n
                yield item


def excess_bound(d, c, q, dm, dq, label_upper, replacement, hidden):
    """Lower bound on 2*delta Mg/e - 1. Label and hidden allowance are Mg per Ti."""
    if min(d, c, q, dm, dq, label_upper, hidden) < 0 or not 0 < replacement <= 1:
        raise ValueError('check balances')
    if max(dm, dq) >= 1 or q <= 0:
        raise ValueError('relative error or charge invalid')
    lower = (1-dm)*d - (1+dm)*c - label_upper/replacement - hidden
    # No inference of a negative host transfer when the label signal is too high.
    return 2*max(0., lower)/(q*(1+dq))-1


def tracer_scenarios():
    d, c = endpoints(3)[0], endpoints(4)[0]
    q = branches()['3-4']/Q1
    grid = [
        ('central', 0., 0., .04, .90, .01),
        ('target', .02, .01, .04, .90, .01),
        ('roomier_target', .02, .01, .02, .90, .01),
        ('exchange_or_hold_up', .02, .01, .10, .90, .01),
        ('poor_replacement', .02, .01, .04, .70, .01),
        ('immobile_or_unaccounted', .02, .01, .04, .90, .03),
        ('large_charge_error', .02, .05, .04, .90, .01),
        ('published_scale_stress', .10, .05, .0, 1., .0),
        ('vacuous', .02, .01, .85, .9, .01)]
    for label, dm, dq, t, r, h in grid:
        limit = r*((1-dm)*d - (1+dm)*c - .75*q*(1+dq) - h)
        lower = excess_bound(d, c, q, dm, dq, t, r, h)
        yield dict(scenario=label, Mg_rel=dm, charge_rel=dq,
                   label_upper_Mg_Ti=t, min_replacement=r, hidden_Mg_Ti=h,
                   total_discharge_deduction_Mg_Ti=t/r+h,
                   max_label_for_half_Mg_Ti=limit,
                   excess_lower=lower, half_gate=lower >= .5)


def geometry():
    # Yoo Methods. Concentration of Mg atoms is twice APC formula concentration.
    for mass in (.4, .8, 7.):
        ti = 1000*mass/TIS2
        for mg_m in (.5, .25):
            for t in (.02, .04):
                # A fully replaced, undiluted fluid. Any solid exchange consumes headroom.
                volume = ti*t/mg_m
                sep = .8*(210+25)*.1  # cm2 * um to microlitres
                yield dict(initial_TiS2_mg=mass, Ti_umol=ti, pulse_Mg_M=mg_m,
                           label_upper_Mg_Ti=t, label_upper_umol=ti*t,
                           ideal_max_residual_uL=volume, separator_geometric_uL=sep,
                           fraction_of_half_filled_separator=volume/(sep*.5))


def roy_bench():
    axes = {'Li': (152.5, 646.5, 300), 'Mg': (1508., 2009., 100),
            'Na': (845., 1284., 250)}
    for cell in ('Li1', 'Mg1', 'Na1', 'Li5', 'Mg5'):
        alkali = cell[:-1]
        x0, xmax, last = axes[alkali]
        inventory = []
        for end in 'DC':
            key = 'R' + cell + end
            m = DATA[key + '_Mg_Ti']
            a = 0 if alkali == 'Mg' else DATA[f'{key}_{alkali}_Ti']
            figs = [(DATA[key + f'_x{t}_px']-x0)*last/(xmax-x0)
                    for t in (45, 60, 80)]
            reading = DATA.get(key + '_text_mAh_g', figs[1])
            inventory.append((m, a, reading, min(figs), max(figs)))
        (d, u, discharge, dmin, dmax), (c, v, charge, cmin, cmax) = inventory
        predicted = 2*(d-c)+u-v
        yield dict(system=cell, capacity_source='text' if cell[-1]=='1' else 'plot',
                   D_mAh_g=discharge, D_plot_min=dmin, D_plot_max=dmax,
                   C_mAh_g=charge, C_plot_min=cmin, C_plot_max=cmax,
                   Mg_D=d, mono_D=u, Mg_C=c, mono_C=v,
                   Mg_only_charge_mAh_g=Q1*2*(d-c),
                   all_cations_charge_mAh_g=Q1*predicted,
                   gap_mAh_g=charge-Q1*predicted,
                   B_C_minus_D_needed_Ti=charge/Q1-predicted,
                   e_gap_first_D=(discharge/Q1-2*d-u if cell[-1]=='1' else ''))


def max_release(d, u, c, v, ratio, absolute_error, scale):
    """Mg and Li per Ti. Errors perturb reported amounts before endpoint scaling."""
    # At discharge, assume every measured cation is in the host. At charge
    # all Li and at most ratio * Li of Mg may be in salt (infinite if None).
    dmax = (2*(d + absolute_error) + u + absolute_error)*(1+scale)
    cmin = 0. if ratio is None else 2*max(0., c-absolute_error-ratio*(v+absolute_error))
    return dmax - cmin*(1-scale)


def salt_stress():
    cell = next(roy_bench())
    for ratio, (err, scale) in product((2, 4, 8, None), [(0,0), (.005,0), (.01,.05), (.02,.10)]):
        emax = max_release(cell['Mg_D'], cell['mono_D'], cell['Mg_C'], cell['mono_C'],
                           ratio, err, scale)
        yield dict(Mg_per_Li_max='unbounded' if ratio is None else ratio,
                   abs_error_per_Ti=err, endpoint_scale_rel=scale,
                   max_electrons_per_Ti=emax, max_release_mAh_g=emax*Q1,
                   shortfall_to_text_mAh_g=max(0., cell['C_mAh_g']-emax*Q1),
                   shortfall_to_plot_min_mAh_g=max(0., cell['C_plot_min']-emax*Q1))


def qu_bench():
    for treatment in ('ISEA', 'SIM'):
        f, cl, mg = (DATA[f'Q{treatment}_{x}_atpct'] for x in ('F','Cl','Mg'))
        # Test both intact salts and simple halide decomposition products.
        for mixture, ceiling in [('intact', f/12+cl/2), ('halides', (f+cl)/2)]:
            for u in (0., .2, .5):
                ratio = ceiling*(1+u)/(mg*(1-u))
                yield dict(sample=treatment, model=mixture, relative_error=u, Mg_atpct=mg,
                           F_per_Cl=f/cl, bulk_F_per_Cl=6*DATA['QMgTFSI2_mmol']/DATA['QMgCl2_mmol'],
                           nominal_Mg_ceiling_atpct=ceiling,
                           Mg_fraction_outside=max(0., 1-ratio),
                           error_to_erase=(mg-ceiling)/(mg+ceiling))


def reservoir():
    cases = [('2mg_beta', 2000/V2O5, 0.), ('7mg_beta', 7000/V2O5, 0.),
             ('conditioned_Mg', 10., .20), ('conditioned_Ca', 10., .14)]
    for name, n, x0 in cases:
        for ceiling in (x0+.53, 2., 5.):
            for v in (600., 1000.):
                required = n*(ceiling-x0)
                yield dict(oxide=name, units_umol=n, x_start=x0, x_end=ceiling,
                           accessible_uL=v, nominal_cation_M=.1,
                           host_need_umol=required, supply_umol=.1*v,
                           reserve_at_host_limit=1-required/(.1*v),
                           x_at_20pct_reserve=x0+.8*.1*v/n,
                           uL_to_supply_host=required/.1,
                           uL_for_20pct_reserve=required/.08)


def zirconium():
    # Convert reported electrochemical x, defined with a 2e normalization,
    # back into charge. Only the separate XRD/EDX columns are metal data.
    for start, stop in [('partial','0'), ('D','0'), ('D','C')]:
        for method in ('EDX', 'XRD'):
            def diff(key, sign=-1):
                return DATA[f'Z_{start}_{key}'] + (
                    sign*DATA[f'Z_{stop}_{key}'] if stop != '0' else 0.)
            mg = diff(method)
            radius = diff(method+'_error', 1)
            e = 2*diff('electrochem')
            yield dict(states=start+'-'+stop, measurement=method,
                       Mg_per_formula=mg, Mg_error_sum=radius,
                       charge_e=e, one_per_Mg_error=mg/e-1,
                       two_per_Mg_error=2*mg/e-1,
                       excess_min=2*(mg-radius)/e-1, excess_max=2*(mg+radius)/e-1,
                       two_per_Mg_within_ten_percent=abs(2*mg/e-1)<=.10)


def vanadium():
    for method in ('EDS', 'ICP'):
        a, b = DATA['V4_Mg_V_ICP'], DATA['V2_Mg_V_ICP']
        cl = a/DATA[f'V4_Mg_Cl_{method}'] - b/DATA[f'V2_Mg_Cl_{method}']
        yield dict(stage_difference='4_minus_2', Mg_Cl_source=method, Mg_V_source='ICP',
                   delta_Mg_per_V=a-b, delta_Cl_per_V=cl, apparent_e_per_V=2*(a-b)-cl)


def calcium():
    # Jeon et al. SI Table S1, elemental ppm not the rounded formula.
    mass = V2O5 + .28*40.078 + 18.015
    def x(endpoint, side):
        return (2*50.9415/40.078 * (DATA[f'J{endpoint}_Ca_ppm'] + .05*side)
                /(DATA[f'J{endpoint}_V_ppm'] - .05*side))
    for high, low in [('pristine', 'C1'), ('D1','C1'), ('D1','C2')]:
        dx = x(high, 0) - x(low, 0)
        below = x(high, -1) - x(low, 1)
        above = x(high, 1) - x(low, -1)
        yield dict(states=high+'-'+low, Ca_high_per_V2=x(high, 0), Ca_low_per_V2=x(low, 0),
                   reported_x_difference=DATA[f'J{high}_Ca_V2']-DATA[f'J{low}_Ca_V2'],
                   ppm_x_difference=dx, rounding_low=below, rounding_high=above,
                   mAh_g_pristine_hydrate=dx*2*F/(3.6*mass),
                   hidden_Ca_for_0p477=.477-dx,
                   symmetric_scale_to_0p477=(.477-dx)/(x(high,0)+x(low,0)))


def tables():
    return {'same_totals.csv': identical_totals(), 'calcium.csv': calcium(),
            'pulse_results.csv': read_examples(ROOT/'simulated_inputs.csv'),
            'thiospinel.csv': zirconium(), 'vs4.csv': vanadium(),
            'chloride.csv': chloride_balance(), 'precision.csv': yoo_sensitivity(),
            'carriers.csv': intervals(), 'tracer.csv': tracer_scenarios(),
            'geometry.csv': geometry(), 'titanium.csv': roy_bench(),
            'borate.csv': salt_stress(), 'copper.csv': qu_bench(),
            'reservoir_limits.csv': reservoir()}


def render(rows):
    rows = list(rows)
    output = StringIO()
    w = csv.DictWriter(output, fieldnames=list(rows[0]), lineterminator='\n')
    w.writeheader()
    for record in rows:
        w.writerow({k: (f'{v:.8f}' if isinstance(v, float) else v)
                    for k, v in record.items()})
    return output.getvalue()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    for filename, values in tables().items():
        text = render(values)
        if args.write:
            (ROOT / filename).write_text(text)
        print(filename, len(text.splitlines())-1, 'rows')
    for row in chloride_balance():
        if row['branch'] == '3-4':
            print(f"{row['model']} {row['assay_mAh_g']:.1f} vs "
                  f"{row['electrical_mAh_g']:.1f} mAh/g")
