"""Rebuild the public F18 device tables using scalar measurements only."""
from pathlib import Path
from math import inf
import csv
import argparse
import io
import json
from stock import MG, CA, AREA, equivalent

HERE = Path(__file__).resolve().parent
TARGET = 100.  # Wh/kg
CU = 8.960
AL = 2.699
TI = 4.540
RHO_CA = 1.550
RHO_MG = 1.740


def foil(um, rho):
    return um*rho*.1  # mg / cm²


# Nominal anhydrous solutes, g per mole, atomic masses in g/mol.
H, C, O, B, CL, FL = 1.008, 12.011, 15.999, 10.81, 35.45, 18.9984
PHMGCL = 6*C+5*H+24.305+CL
APC = (.4*PHMGCL+.25*(26.9815+3*CL))/1000  # mg per microlitre
BORATE = (40.078+2*B+8*(3*C+H+6*FL+O))*.4/1000
CU12 = foil(12,CU)
CA_COLLECTORS = foil(12,AL)+foil(1,TI)


def measured():
    return json.loads((HERE/'observations.json').read_text())


def curves(raw):
    report = dict(zip(('Ca50','Ca100','Ca200','Ca500'), raw['calcium']['ragone']))
    for name,pair in raw['curves'].items():
        d,c = pair['discharge'],pair['charge']
        if name.startswith('Ca'):
            rate = int(name[2:].split('_')[0])
        elif 'Fast' in name:
            rate = 560
        else:
            rate = 14 if name=='MgSS1' else 140
        ref_p,ref_e = report.get(name,('',''))
        yield dict(profile=name, rate_mA_g=rate,
                   q_discharge=d['capacity'], mean_V=d['mean_V'],
                   discharge_Wh_kg=d['energy'], low=d['low'], high=d['high'],
                   power_W_kg=rate*d['mean_V'], published_Ca_Wh_kg=ref_e,
                   published_Ca_W_kg=ref_p, q_charge_start=c['start'],
                   q_charge_end=c['stop'], charge_Wh_kg=c['energy'],
                   output_over_charge=d['energy']/c['energy'])


def window(cost, voltage_E, fraction, q, stock):
    """Feasibility of a dry 100 Wh/kg target under loading transfer.

    cost is nonpositive-electrode mass in mg/cm². stock is usable metal mAh/cm².
    The molecular capacity q is in mAh/g, voltage_E in Wh/kg of positive active.
    """
    room = voltage_E/TARGET-1/fraction
    minimum = cost/room if room>0 else inf
    maximum = 1000*stock/q
    return dict(min_load=minimum, max_load=maximum, possible=int(minimum<=maximum),
                best_Wh_kg=voltage_E/(1/fraction+cost/maximum))


def mass_row(name, obs, loading, fraction, metal, usable, support, liquid):
    fixed = metal+support+liquid
    cap = loading*obs['capacity']/1000
    energy = loading*obs['energy']/1000
    mass = loading/fraction+fixed
    return dict(case=name,active_mg_cm2=loading,fraction=fraction,
                metal=metal, support=support, liquid_terms=liquid,
                total_included=mass, discharge_mAh_cm2=cap,
                discharge_mWh_cm2=energy, metal_over_discharge=usable/cap,
                limit_Wh_kg=1000*energy/mass,
                remaining_mg_cm2=1000*energy/TARGET-mass,
                **window(fixed,obs['energy'],fraction,obs['capacity'],usable))


def budgets(raw):
    for key in ('MgSS1','MgSS2','MgFast1','MgFast2'):
        data = raw['curves'][key]['discharge']
        for tag,bp,cu,fluid in [
                ('pair',2.4,0,0), ('separate_binder',2.4/.9,0,0),
                ('low_BP',.5/.9,0,0), ('Cu',2.4,CU12,0),
                ('Cu_solute100',2.4,CU12,100*APC/AREA),
                ('Cu_solute200',2.4,CU12,200*APC/AREA),
                ('Cu_unitrho100',2.4,CU12,100/AREA),
                ('Cu_unitrho200',2.4,CU12,200/AREA)]:
            yield mass_row(key+'_'+tag,data,5.8,.8,2.2,.0022*MG,bp+cu,fluid)
    for key in ('Ca50','Ca50_20','Ca500'):
        data = raw['curves'][key]['discharge']
        for tag,mass in [('method',1.7), ('axis',raw['plot']['implied_mg']/9)]:
            for f in (.35, .7/1.5, .7):
                for coating,um,collector,fluid in [
                        ('pair',300,0,0), ('solute',300,CA_COLLECTORS,500*BORATE/9),
                        ('unitrho',300,CA_COLLECTORS,500/9),
                        ('film_dry',10,CA_COLLECTORS,0),
                        ('film_solute',10,CA_COLLECTORS,500*BORATE/9)]:
                    metal = foil(um,RHO_CA)
                    yield mass_row(f'{key}_{tag}_{f:.4f}_{coating}',data,mass,f,
                                   metal,metal*CA/1000,collector,fluid)


def ca_limits(raw):
    first = raw['curves']['Ca50']['discharge']['capacity']
    for key in ['Ca50','Ca50_20','Ca100','Ca200','Ca500']:
        d = raw['curves'][key]['discharge']
        for excess in [1,1.5,2]:
            # Hold the initial metal capacity fixed at the 50 mA/g basis.
            ratio = excess * first/CA
            yield dict(profile=key,metal_ratio_to_first=excess,metal_g_g=ratio,
                       min_active_fraction=1/(d['energy']/TARGET-ratio),
                       best_if_35=d['high']/(1/.35+ratio),
                       best_if_70=d['high']/(1/.70+ratio))


def controls(raw):
    for key,(bp,plain) in raw['magnesium']['controls'].items():
        # 50 mA/g at both electrodes, hence distinct active discharge times.
        for um in (25,50,100):
            for load in (1.,5.8):
                a = load/.8 + CU12 + 2.4 + 2.2
                b = load/.8 + foil(um,RHO_MG)
                yield dict(cycles=key, foil_um=um, scale_mg_cm2=load,
                           ratio_capacity=bp/plain, t_BP_h=bp/50, t_Mg_h=plain/50,
                           threshold_if_massless_common=plain*a/(bp*b),
                           threshold_all_common=plain/bp*max(1.,a/b))


def pouch(raw):
    z = raw['pouch']
    for key,upper in z['full'].items():
        lower = z['omit'][key]
        d,c = lower['output'],lower['input']
        u,v = upper['output'],upper['input']
        yield dict(pairs=key, apparent_D_min=d['capacity'], apparent_D_max=u['capacity'],
                   apparent_C_min=c['capacity'], apparent_C_max=v['capacity'],
                   out_mWh_min=d['low'], out_mWh_max=u['high'],
                   in_mWh_min=c['low'], in_mWh_max=v['high'],
                   return_min=d['low']/v['high'], return_max=u['high']/c['low'],
                   high_V_min_share=lower['charge_high']/v['capacity'])


def pouch_mass(raw):
    def example(name, area, energy, metal, known, salt, volume):
        return dict(case=name, area_cm2=area, discharge_mWh=energy,
                    mWh_cm2=energy/area, budget_mg=1000*energy/TARGET,
                    included_metal_mg=metal, included_collector_mg=known,
                    solute_mg=salt, min_mg=metal+known+salt,
                    max_Wh_kg=1000*energy/(metal+known+salt),
                    rho1_Wh_kg=1000*energy/(metal+known+volume))
    # Mg has unknown loadings. Omit Mg, BP, positive coating and positive foil.
    first = raw['pouch']['first']
    for tag,volume in [('specific',500),('general',200)]:
        yield example('Mg_'+tag,7.5,first['energy'],0,7.5*CU12,volume*APC,volume)
    for tag,mg in [('method',1.7*9),('axis',raw['plot']['implied_mg'])]:
        for um in (300,10):
            # Deliberately omit entire positive coating for this bound only.
            yield example(f'Ca_{tag}_{um}',9,
                          raw['curves']['Ca50']['discharge']['energy']*mg/1000,
                          9*foil(um,RHO_CA),9*CA_COLLECTORS,500*BORATE,500)


def audit(raw):
    mg = raw['curves']['MgSS1']['discharge']
    ca = raw['curves']['Ca50']['discharge']
    ca_end = raw['curves']['Ca50_20']['discharge']
    pair_fraction = 5.8/(5.8/.8+2.2+2.4)
    additives = raw['calcium']['additives']
    out = dict(Mg_paper_mean_pair_Whkg=552*1.15*pair_fraction,
               Mg_paper_plateau_pair_Whkg=552*1.25*pair_fraction,
               Mg_trace_plateau_pair_Whkg=mg['capacity']*1.25*pair_fraction,
               Mg_trace_pair_Whkg=mg['energy']*pair_fraction,
               MgSS1_nominal_np=.0022*MG/(5.8*560/1000),
               Mg_CuBP_equivalent_foil_um=10*(2.4+2.2+CU12)/RHO_MG,
               Mg_apc_mg_per_uL=APC,Ca_borate_mg_per_uL=BORATE,
               Ca_method_NP=foil(300,RHO_CA)*CA/(ca['capacity']*1.7),
               Ca_reported_NP_implied_um=142*ca['capacity']*1.7/CA*10/RHO_CA,
               Ca_thin_NP=foil(10,RHO_CA)*CA/(ca['capacity']*1.7),
               Ca_Q20_ratio=ca_end['capacity']/ca['capacity'],
               Ca_E20_ratio=ca_end['energy']/ca['energy'],
               Mg_terminal_first_error_mWh=raw['pouch']['first']['start']*2.12,
               Mg_all_D_lower=raw['pouch']['first']['capacity']
                   +raw['pouch']['omit']['1-50']['output']['capacity'],
               Mg_all_D_upper=raw['pouch']['first']['stop']
                   +raw['pouch']['full']['1-50']['output']['capacity'],
               Mg_100uL_reserve=equivalent(100))
    for k,branch in enumerate(('discharge','charge')):
        out['Ca_corrected_'+branch] = (additives['COF'][0]-additives['CNT'][k]
                                       - .2/.35*additives['SuperP'][k])
    return [dict(metric=k,value=v) for k,v in out.items()]


def joint(raw):
    """Transfer between Fig 6d and 6e, with a fixed Mg credit per recharge.

    The largest observed first-discharge energy in the adjacent-value box
    maximizes the allowed extra mass. The 225-cycle trajectory sets a
    necessary reserve at the reported initial metal, or vice versa.
    """
    energy = raw['curves']['MgFast1']['discharge']['high']*.0058
    for z in raw['magnesium']['stock']:
        if z['cycles'] != 225 or z['ce_shift_pp'] != 0 or z['available_uL'] != 0:
            continue
        reserve = z['minimum_reserve']
        minimum_fill = reserve/equivalent(1.)
        metal_only = z['minimum_metal']*1000/MG
        budget = energy*1000/TARGET-5.8/.8-2.4-CU12
        with_salt = 2.2 + minimum_fill*APC/AREA
        # Last upper constraint binds without reserve, hence for any credit
        # alpha <= alpha_max(L=0) + L/C_last. For every prefix C_i<=C_last,
        # M+L >= D_{i+1}-alpha_max(L=0)*C_i. Even allowing less initial
        # metal, each microlitre can displace at most its own Mg-equivalent.
        if z['binding_high'] != z['cycles']-1:
            raise ValueError('Revisit the active upper bound')
        fill_penalty = APC/AREA - equivalent(1.)*1000/MG
        if fill_penalty <= 0:
            raise ValueError('Invalid solution mass')
        relaxed_fill = (budget-metal_only)/fill_penalty
        yield dict(shift=z['shift'],ce_independent_threshold_pp=raw['magnesium']['tol_pp'][z['shift']],
                   max_metal_plus_electrolyte_mg_cm2=budget,
                   required_reserve_mAh_cm2=reserve, equivalent_uL=minimum_fill,
                   metal_and_solute=with_salt, remaining_if_salt=budget-with_salt,
                   closed_metal_mg_cm2=metal_only, remaining_if_closed=budget-metal_only,
                   upper_fill_any_metal_uL=relaxed_fill,
                   max_Cu_um_at_100uL=(budget+CU12-2.2-100*APC/AREA)*10/CU)


def tables():
    z = measured()
    return dict(profiles=list(curves(z)),budgets=list(budgets(z)),
                calcium=list(ca_limits(z)),controls=list(controls(z)),
                stock=z['magnesium']['stock'], pouch=list(pouch(z)),
                pouches=list(pouch_mass(z)), joint=list(joint(z)), audit=audit(z))


def render(rows):
    buf = io.StringIO()
    writer = csv.writer(buf,lineterminator='\n')
    writer.writerow(rows[0])
    for row in rows:
        writer.writerow(f'{x:.8f}' if isinstance(x,float) else x for x in row.values())
    return buf.getvalue()


def verify(write=False):
    for name,rows in tables().items():
        path = HERE/(name+'.csv')
        if write:
            path.write_text(render(rows))
        elif path.read_text() != render(rows):
            raise ValueError('Result mismatch '+name)


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true')
    verify(parser.parse_args().write)
