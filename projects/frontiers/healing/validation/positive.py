"""Independent NCM transfer challenge using the same conditional stack budget."""
import json
from core import HERE, F, SI, LI
from budget import Budget, bounds
from transfer import energies


def delivered(mass, li_fraction, nu, utilization):
    return mass / 1000 * F * utilization * (nu * (1 - li_fraction) / SI - li_fraction / LI)


def loading_range(E, c, reserve, ratio, target, fixed, beta):
    """Increasing Wh/kg vs active mass, decreasing acceptance ratio vs active mass."""
    upper = 1000 * reserve / (ratio * c)
    denominator = E - (1 + beta) * target
    if denominator <= 0:
        return None, upper
    return fixed * target / denominator, upper


def substitution():
    b = Budget(**json.loads((HERE / "case.json").read_text()))
    out = bounds(b)
    yield ("Ham_x", "stress", "wh_kg_active", "out_mAh_g", "mean_V", "in_mAh_g",
           "li_policy", "inward_mAh", "at_30mg_Wh_kg", "at_30mg_ratio", "min_mg_to_400",
           "max_mg_for_ratio", "max_Wh_kg", "allowable_extra_mg_at_400", "max_ratio_for_400")
    # Oppose uncertainties for separate energy and inventory constraints.
    for x, end in ((0, 337), (1, 329)):
        for d, (q, energy) in zip((-1, 0, 1), energies(x, ncm=True), strict=True):
            c = (end - 69 - 4 * d) * 250 / (298 + 2 * d)
            for policy in ("center", "best", "uniform"):
                # 'best' uses the most favorable permissible element content for
                # a robust design. 'uniform' relaxes error and release constraints.
                if policy == "uniform":
                    # Deliberately favorable bound even allowing a 10.1 mg
                    # all-Si electrode with no lithium budget, same utilization.
                    m, f = b.anode_mg + b.mass_error_mg, 0
                else:
                    m = b.anode_mg - b.mass_error_mg
                    f = out["midpoint_li_fraction" if policy == "center"
                            else "target_li_fraction_min"] + b.li_fraction_error
                cap = delivered(m, f, b.endpoint, b.inward_utilization)
                fixed = b.anode_mg + b.mass_error_mg + 10
                beta = 3.5 / 30
                required, limit = loading_range(energy, c, cap, b.min_ratio,
                                                b.energy_Wh_kg, fixed, beta)
                total = fixed + (1 + beta) * limit
                yield (x, d, energy, q, energy / q, c, policy, cap, energy * 30 / (fixed + 33.5),
                       cap / (c * 0.030), required, limit, energy * limit / total,
                       energy * limit / b.energy_Wh_kg - total,
                       1000 * cap / (required * c) if required else "")


def thin_stack():
    """Retrospective 300 Wh/kg repeating-unit screen. The positive curve is transferred."""
    from budget import fraction
    b = Budget(**json.loads((HERE / "case.json").read_text()))
    # 0.55 mg cap over 9.45 mg Li0.25Si, with uncertainty in *total* composition.
    f = 0.055 * fraction(b.cap_x) + 0.945 * fraction(b.core_x)
    cap = delivered(9.9, f + 0.002, 3.75, 0.75)
    release = 9.9 * (f - 0.002) / LI * 0.5 * F / 1000
    yield ("Ham_x", "stress", "separator_mg", "positive_active_fraction", "energy_multiplier",
           "min_Wh_kg", "min_ratio", "min_outward_mAh", "min_inward_mAh", "max_separator_mg",
           "max_packaging_mg", "max_energy_loss_fraction", "min_utilization", "intersection")
    for r in substitution():
        if r[6] != "best":
            continue
        x, d, energy, _, _, c = r[:6]
        ratio = 1000 * cap / (28.8 * c)
        for se in (5, 10):
            for active in (30 / 33.5, 0.85, 0.70):
                mass = 10.1 + 5 + se + 28.5 / active
                allowed = 28.5 * energy / 300
                for k in (1, 0.98, 0.95):
                    w = k * 28.5 * energy / mass
                    yield (x, d, se, active, k, w, ratio, release, cap, se + k * allowed - mass,
                           k * allowed - mass, 1 - mass / allowed, 0.75 * 3.3 / ratio,
                           w >= 300 and ratio >= 3.3 and release >= 1.5)
