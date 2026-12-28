"""Offline reanalysis of MgCrMnO4. Times in h, angles in degrees of 2 theta."""
import argparse
import csv
from io import StringIO
from itertools import product
from math import asin, degrees, exp, sqrt
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
with (ROOT/'published.csv').open() as f:
    PUB = {x['name']:float(x['value']) for x in csv.DictReader(f)}


def inputs(name):
    return np.genfromtxt(ROOT/(name+'.csv'), delimiter=',', names=True)


P = inputs('traces')
SITES = {name:inputs(name) for name in ('figure4','fixed','free')}
MAIN = SITES['figure4']
PX_DEG = (695.6-458.47)/.4
SCAN = 'mid28_165'
Q_MG = 2*96485.33212/(3.6*(24.305+51.9961+54.938044+4*15.999))
RATE = PUB['nominal_mAh_g']/20
START = 25.
END = 42.5


def bragg(a):
    return 2*degrees(asin(PUB['wavelength_A']*sqrt(32)/(2*a)))


def value(table, field, when, radius=.25):
    times = table['hour']
    if when == 0:
        rows = (times > 0) & (times<=2)
    else:
        rows = abs(times-when) <= radius
    return float(np.nanmedian(table[field][rows]))


def sites(name, when, h=70, radius=.25):
    # Absolute d differs across models. Use changes within each model only.
    table = SITES[name]
    abc = [value(table, k+str(h), when, radius) for k in 'ac']
    abc.append(.18 if name == 'figure4' else value(table, 'd'+str(h), when, radius))
    return np.array(abc)


def reversal(channel=SCAN, drift=0., baseline_end=2., lag=0.):
    x = P[channel]
    ref = np.median(x[P['hour']<=baseline_end])
    armed = np.max(x[P['hour']<=START]) >= ref+5
    times = P['hour'][(P['hour']>START)&(P['hour']<=END)&(x+drift<=ref)]
    if not armed or not times.size:
        raise ValueError('No return')
    return float(times[0])+lag


def compare_scans():
    # Independent extraction of the waterfall and lattice track, shared XRD data.
    a0 = value(MAIN,'lattice_A',0)
    ref = value(P, SCAN, 0)
    for row in P:
        t = row['hour']
        if t > END:
            break
        a = value(MAIN,'lattice_A',t)
        measured = (row[SCAN]-ref)/PX_DEG
        expected = bragg(a)-bragg(a0)
        yield dict(hour=t, observed_change_deg=measured,
                   lattice_A=a, bragg_change_deg=expected,
                   difference_deg=measured-expected)


def state_records():
    for t in (0.,25.,27.5,29.5,reversal(),31.,33.,42.5,46.6):
        for mode in SITES:
            x = sites(mode, t, radius=.5 if t==33. else .25)
            delta = x-sites(mode,0)
            yield dict(hour=t, refinement=mode, a=x[0], c=x[1], d=x[2],
                       sum_Mg_star=x.sum(), delta_sum=delta.sum(),
                       delta_a=delta[0], delta_c=delta[1], delta_d=delta[2],
                       lattice_A=value(MAIN,'lattice_A',t),
                       angle_change_deg=bragg(value(MAIN,'lattice_A',t))-bragg(value(MAIN,'lattice_A',0)))


def location_sensitivity():
    # Same windows and spatial measurements throughout. Perturb digitization.
    for target in (reversal(), 33., 46.6):
        for mode in SITES:
            out = []
            for h, radius, jitter in product((40,70,100),(.18,.25,.50),(-.2,0.,.2)):
                dx = sites(mode, target+jitter, h, radius)-sites(mode, 0, h, radius)
                out.append([*dx, dx.sum(), max(abs(dx[0]),abs(dx[1]))])
            for axis,v in zip(('a','c','d','sum','max_abs_ac'),np.array(out).T):
                yield dict(hour=target, refinement=mode, statistic=axis,
                           min_change=v.min(), max_change=v.max())


def budgets():
    pairs = [(0.,START,-1), (START,reversal(),1), (reversal(),END,1),
             (START,END,1), (END,46.6,-1)]
    for lo,hi,sign in pairs:
        for name in SITES:
            diff = sign*(sites(name,hi)-sites(name,lo))
            actual = (hi-lo)*RATE
            for model, mg, electrons in [('8a_only', diff[0],2),
                                         ('all_sites', diff.sum(),2),
                                         ('one_electron',diff.sum(),1)]:
                equiv = mg*Q_MG*electrons/2
                yield dict(start_h=lo, stop_h=hi, refinement=name, model=model,
                           apparent_Mg_star=mg, structural_mAh_g=equiv,
                           electrical_mAh_g=actual, fraction=equiv/actual,
                           within_10pct=abs(equiv/actual-1)<=.10)


def control_score(method, t, offset, units):
    delta = sites('figure4',t)-sites('figure4',0.)
    return dict(trigger=method, offset=offset, unit=units, hour=t,
                discharge_mAh_g=RATE*(t-START), remaining_to_cutoff_mAh_g=RATE*(END-t),
                site_a_change=delta[0], site_c_change=delta[1], total_change=delta.sum(),
                max_abs_ac=max(abs(delta[0]),abs(delta[1])))


def voltage_return(offset):
    times = MAIN['hour']
    # Ignore the immediate polarity reversal and its nearly horizontal segment.
    keep = (times>25.15)&(times<42.4)&(MAIN['voltage_V']+offset<=-.4)
    return float(times[keep][0])


def controls():
    for shift in (-.4,-.2,-.1,0.,.1,.2,.4):
        yield control_score('carbon_voltage',voltage_return(shift),shift,'V')
    for shift in (-5.,-3.,-1.,0.,1.,3.,5.):
        yield control_score('440_peak',reversal(drift=shift),shift,'px')
    return_charged = Q_MG*(sites('figure4',0)-sites('figure4',25)).sum()
    yield control_score('restore_two_electron_budget', START+return_charged/RATE,0.,'')
    yield control_score('end_of_discharge', END,0.,'')


def trigger_stress():
    for baseline, lag, drift in product((1.5,2.),(0.,.5),(-2.,0.,2.)):
        values = []
        for key in P.dtype.names:
            if key.startswith('mid'):
                t = reversal(key,drift,baseline,lag)
                score = control_score(key,t,0.,'')['max_abs_ac']
                values.append((t,score))
        times,errors = np.array(values).T
        yield dict(baseline_h=baseline, delay_h=lag, drift_px=drift, earliest_h=min(times),
                   latest_h=max(times), min_site_error=min(errors), max_site_error=max(errors))


def mixture():
    # A constructed two-phase counterexample using independently observed endmembers.
    x0 = bragg(PUB['Kwon_pristine_A'])
    high = bragg(PUB['Kwon_charged_A'])-x0
    low = bragg(PUB['Kwon_discharged_A'])-x0
    weight = -low/(high-low)
    for width in (.046296,.050926,.08):
        for fraction in (.10,.25,.50,1.):
            # Excess variance is exact if all phases have equal finite variance.
            # Convert to a Gaussian-equivalent width only for comparison.
            extra = -high*low*fraction
            eq_width = sqrt(width**2+8*np.log(2)*extra)
            yield dict(outside_intensity=fraction, high_shift_deg=high, low_shift_deg=low,
                       high_area_share=weight*fraction, low_area_share=(1-weight)*fraction,
                       pristine_area_share=1-fraction, extra_variance_deg2=extra,
                       base_gaussian_width_deg=width, equivalent_width_deg=eq_width,
                       fractional_width_gain=eq_width/width-1,
                       detectable_at_15pct=eq_width/width>1.15)


def wing_aliases():
    # Exact zero of the outer-wing midpoint for a pair of unit-height Gaussians.
    # Their areas are equal before weighting. The threshold is relative to
    # a single peak containing all intensity, not the new mixture maximum.
    x0 = bragg(PUB['Kwon_pristine_A'])
    high = bragg(PUB['Kwon_charged_A'])-x0
    low = bragg(PUB['Kwon_discharged_A'])-x0
    for width, threshold in product((.046296,.050926), (.04,.10,.20)):
        variance = width**2/(8*np.log(2))
        def peak(x,center):
            return exp(-(x-center)**2/(2*variance))
        def solve(h):
            a = peak(h,high)-peak(-h,high)
            b = peak(-h,low)-peak(h,low)
            w = b/(a+b)
            return w, w*peak(h,high)+(1-w)*peak(h,low)
        lo,hi = max(high,-low), .25
        if not solve(lo)[1]>threshold>solve(hi)[1]:
            raise ValueError('unbracketed crossing')
        for _ in range(60):
            mid = (lo+hi)/2
            if solve(mid)[1]>threshold:
                lo = mid
            else:
                hi = mid
        w = solve(mid)[0]
        gain = sqrt(1+w*(1-w)*(high-low)**2/variance)-1
        yield dict(base_width_deg=width, level=threshold, wing_offset_deg=mid,
                   high_area_share=w, centroid_shift_deg=w*high+(1-w)*low,
                   fractional_width_gain=gain)


def mass_trap():
    # Deliberate negative control. Whole incoming complexes do not have to
    # remain in a deposit, and deposits can include nonionic mass.
    with (ROOT/'eqcm_legend.csv').open() as f:
        for row in csv.DictReader(f):
            val = float(row['g_per_mol_e'])
            apparent = (val-24.305/2)/(24.305/2+35.45)
            yield dict(**row, apparent_MgCl_fraction=apparent,
                       DME_equivalent_per_e=(val-24.305/2)/90.122)


def width_budget():
    # Conditional bound on intensity at least g from the initial angle.
    g = bragg(PUB['Kwon_pristine_A'])-bragg(PUB['Kwon_discharged_A'])
    for w, u in product((.046296,.050926), (0.,.002,.004,.006,.007)):
        v0 = w**2/(8*np.log(2))
        allowance = .1*g*g-u*u
        yield dict(reference_width_deg=w, center_error_deg=u, exclusion_deg=g,
                   max_width_gain_90pct=(sqrt(1+allowance/v0)-1 if allowance>=0 else ''),
                   worst_outside_at_15pct=min(1., (v0*(1.15**2-1)+u*u)/(g*g)),
                   center_only_ceiling_deg=g*sqrt(.1))


def neutron():
    # Illustrative linear contrast. XRD effective ratio from Yin et al.
    r, s = 2., -3.73/5.375
    load = PUB['current_uA']/RATE # microamp / (mA/g) = mg
    for dx, dn in product((.01,.03,.05),(.005,.01,.02,.03)):
        yield dict(XRD_error_Mg_units=dx, ND_error_Mg_units=dn,
                   Mg_bound=(r*dn-s*dx)/(r-s), Mn_bound=(dx+dn)/(r-s),
                   max_ND_for_0p03=((r-s)*.03+s*dx)/r, nominal_mass_mg=load,
                   Mn_ug_to_mimic_0p03=load*1000*.03/r*54.938044/195.235144)


def outputs():
    return {'angle_check':compare_scans(), 'states':state_records(),
            'location_stress':location_sensitivity(), 'budgets':budgets(),
            'controls':controls(), 'peak_stress':trigger_stress(),
            'mixture':mixture(), 'wing_aliases':wing_aliases(),
            'contrast':neutron(), 'mass_trap':mass_trap(),
            'width_budget':width_budget()}


def render(rows):
    rows = list(rows)
    f = StringIO()
    writer = csv.DictWriter(f,list(rows[0]),lineterminator='\n')
    writer.writeheader()
    for row in rows:
        writer.writerow({k:round(float(v),8) if isinstance(v,float) else v for k,v in row.items()})
    return f.getvalue()


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true')
    opts=parser.parse_args()
    for key,rows in outputs().items():
        table=render(rows)
        if opts.write:
            (ROOT/(key+'.csv')).write_text(table)
    diff=np.array([x['difference_deg'] for x in compare_scans()])
    print(f'440 return at {reversal():.3f} h. {len(diff)} traces through discharge.')
    print(f'Angular RMS difference from lattice profile {np.sqrt(np.mean(diff**2)):.6f} deg')
