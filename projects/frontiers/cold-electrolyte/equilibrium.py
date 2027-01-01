"""EC solid-liquid equilibrium check for LiPF6 in *two* solvents.

Self and Bergstrom, J. Phys. Chem. Lett. 15 (2024), 416-421.
https://doi.org/10.1021/acs.jpclett.3c03169, eqs. 1-7, Tables 1-3.
No PC or LiFSI parameters. A computed EC liquidus is neither a measured
nucleation temperature nor a predictor of a particular conductivity.
"""
from math import exp, log

from study import load, groups

R = 8.314462618  # J/(mol K)
TF = 273.15 + 38.1
DH = 13020.0  # J/mol, neglects heat capacity variation


def equilibrium_activity(temp_C):
    if temp_C <= -273.15:
        raise ValueError('Absolute temperature must be positive')
    return exp(DH / R * (1/TF - 1/(temp_C + 273.15)))


def activity(ec, m):
    """EC weight fraction of EC+EMC, salt mol/kg solvent. EC-only solid model."""
    if not (0 < ec <= 1 and 0 <= m <= .95):
        raise ValueError('Outside the composition or molality domain')
    e, u = ec/.088062, (1-ec)/.104105  # mol per kg solvent
    y = u/(e+u)
    ideal = e/(e+u+2*m)
    solvents = -.66992*y**2 + 4.2840*y**3 - 2.5671*y**4
    salt = .042895*m**1.5 - .38832*m**2 + .066300*m**2.5 - .017291*m**3
    ternary = 2.7936*m**1.5*y**2 - 7.8747*m**1.5*y**3 + 1.7636*m**2*y**2
    return ideal*exp(solvents + salt + ternary)


def liquidus(ec, m):
    return 1/(1/TF - R*log(activity(ec, m))/DH) - 273.15


def crossing(target_C, m):
    """A bracketed EC-branch solution only. No assumption about other solids."""
    left, right = .20, .75
    if not liquidus(left, m) < target_C < liquidus(right, m):
        raise ValueError('Unbracketed EC crossing')
    for _ in range(60):
        mid = (left+right)/2
        if liquidus(mid, m) < target_C:
            left = mid
        else:
            right = mid
    return (left+right)/2


def row(name, w, m):
    a = activity(w, m)
    t = liquidus(w, m)
    return dict(composition=name, EC_wt_pct=100*w, EMC_wt_pct=100*(1-w), LiPF6_mol_kg=m,
                EC_activity=a, EC_liquidus_C=t,
                reduction_needed_to_minus20=max(0, 1-equilibrium_activity(-20)/a),
                reduction_if_five_C_colder=max(0, 1-equilibrium_activity(-20)/equilibrium_activity(t-5)))


def results():
    matches = [z[0] for z in groups(load()['Y']).values() if
               z[0].fsi == 0 and z[0].solvent[1] == 0 and z[0].solvent[0] > 0
               and z[0].molal <= .95]
    models = [row(c.recipe, c.solvent[0]/100, c.molal) for c in matches]
    for m in (.85, .90, .95):
        models.extend(row('comparison', w, m) for w in (.3, .5, .63, .7))
    targets = [dict(LiPF6_mol_kg=m, T_C=t, equilibrium_activity=equilibrium_activity(t),
                    EC_wt_pct=100*crossing(t, m))
               for m in (.85, .9, .95) for t in (-30, -20, -10, 0)]
    return dict(equilibrium=models, activity_targets=targets)
