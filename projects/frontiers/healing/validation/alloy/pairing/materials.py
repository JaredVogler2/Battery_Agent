"""Compare three measured positive profiles, including two substituted oxides."""
from dataclasses import replace
from pair import Model, AREA, FOILS, MASS, FORMULATION, HERE, K, raw, tab_offset
from limits import truncate

DIRECTIONS = {"pre": (4., 8*93/195), "plain": (0.,10*300/404)}


def setup():
    """Load once. A fresh process can also call exact_pair directly."""
    return raw()


def level(host, correction=True):
    return tab_offset() if correction and host == "O2" else 0.


def exact_pair(negative, positive, **kwargs):
    """Constrain the positive to deliver exactly the negative's measured input."""
    stock, q = DIRECTIONS[negative]
    model = Model(negative, positive, initial=stock+q, **kwargs)
    loading = 1000*q/model.input
    return model, loading


def matched():
    yield ("negative positive O2_case cutoff_V added_drop_V m_positive_mg_cm2 "
           "dose_mAh_cm2 I_mAh_cm2 initial_mAh_cm2 total_mg_cm2 first_q first_V first_net_mWh "
           "first_Wh_kg first_stop same_q same_V same_net_mWh same_Wh_kg same_stop "
           "phi_at_300_first phi_at_300_same minimum_alpha_to_300")
    for neg in DIRECTIONS:
        for host in ("Al","Mo","O2"):
            for corr in ([True,False] if host == "O2" else [False]):
                for cutoff in (2.,2.4,3.):
                    for drop in (0.,.05,.1,.2):
                        t,m = exact_pair(neg,host,cutoff=cutoff,delta_pos=level(host,corr),
                                         added_drop=drop)
                        a = t.run(m)
                        b = truncate(t,m,a,a.charge_mAh)
                        phi = 1/FORMULATION[host]

                        def minimum(out):
                            budget = out.net_mWh*1000*(1-t.hardware)/300
                            gap = budget-out.mass_mg*(1-t.hardware)+m/phi
                            return m/gap if gap > 0 else None

                        demand = a.mass_mg*.30
                        # alpha is retained energy if the same charge is still delivered.
                        yield (neg,host,"shifted" if corr else "digitized",cutoff,drop,m,
                               a.preload_mAh,a.charge_mAh,t.initial,a.mass_mg,
                               a.return_mAh,a.mean_V,a.net_mWh,a.Wh_kg,a.stop,
                               b.return_mAh,b.mean_V,b.net_mWh,b.Wh_kg,b.stop,
                               minimum(a),minimum(b),demand/b.net_mWh)


def scaled(model, m, phi, goal=300.):
    """Formal co-scaling of both electrode layers, Li and all charge per area."""
    if not (0 < phi <= 1 and goal > 0):
        raise ValueError("Check active mass fraction and target")
    trial = model.run(m)
    trial = truncate(model,m,trial,trial.charge_mAh)
    growing = m/phi + AREA*(MASS[model.negative]+1000*trial.preload_mAh*model.precursor/K)
    fixed = FOILS+AREA*model.sheet
    credit = 1000*trial.net_mWh*(1-model.hardware)
    allowance = credit/goal-growing
    return (credit/(fixed+growing), credit/growing,
            fixed*m/allowance if allowance > 0 else None,
            credit/(fixed*m/6+growing), allowance-fixed)


def loadings():
    yield ("cutoff added_drop_V sheet_mg_cm2 hardware positive_fraction "
           "same_Wh_kg asymptote_Wh_kg min_positive_mg_cm2_for_300 "
           "Wh_kg_co_scaled_to_6mg_cm2 extra_dry_allowance_mg_cm2")
    for cutoff in (2.,3.):
        for loss in (0.,.05,.1):
            for sheet in (2.46,3.28,7.9):
                for hw in (0.,.10):
                    for phi in (.5,.6,.7,.75,.8,1.5/1.762,.90,1.):
                        t,m = exact_pair("pre","Al",cutoff=cutoff,sheet=sheet,
                                         hardware=hw,added_drop=loss)
                        yield cutoff,loss,sheet,hw,phi,*scaled(t,m,phi)
