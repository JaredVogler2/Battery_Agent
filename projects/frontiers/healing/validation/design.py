"""Reconstruct Table R2, then enforce a directional reserve on the same mass basis."""
from core import F, LI, SI, ENDPOINTS, hosts, net, rich


def projections():
    yield ("SSE_mg", "positive_mg", "q_mAh", "nu", "max_net_mAh_g", "max_ratio_10mg",
           "required_nu_10mg", "required_mg", "reported_calc_Wh_kg",
           "Wh_kg_at_required_mass", "Wh_kg_limit_no_thinning", "added_mg_until_300_Wh_kg")
    n_si, n_li, _ = rich(0.25)
    for se in (30, 20, 10):
        for pos, q in [(16.5, 3), (33.5, 6)]:
            for nu in ENDPOINTS:
                cap = net(rich(0.25), nu)
                req = 3.3 * q
                e = q * 3.6 * 1000
                req_nu = (n_li + req / (0.010 * F)) / n_si
                m = req * 1000 / cap
                yield (se, pos, q, nu, cap, 0.010 * cap / q, req_nu, m, e / (se + pos + 10),
                       e / (se + pos + m), e / (se + pos + max(m, 10)), e / 300 - se - pos - m)


def cap_budget(core, nu, utilization, other_mg=0, target=400):
    """Maximum lithium-rich layer with a specified core.

    Inventory is a whole-electrode balance. The cap's excess lithium, if any,
    must be subtracted before applying utilization to positive net headroom.
    """
    if not (0 < utilization <= 1 and other_mg >= 0 and target > 0):
        raise ValueError("Invalid design")
    available = 6 * 3.6 * 1000 / target - 43.5 - other_mg
    q = net(core, nu)
    cap = net(hosts(4.2), nu)
    if q <= cap:
        raise ValueError("Non-improving core")
    return available, (available * q - 19800 / utilization) / (q - cap)


def envelopes():
    yield ("core", "nu", "utilization", "other_mg", "target_Wh_kg", "anode_budget_mg",
           "signed_cap_ceiling_mg", "possible_with_nonzero_cap", "max_cap_fraction")
    for name, material in [("50Si50alloy", rich(0.50)), ("Li1Si", hosts(1)), ("Si", hosts())]:
        for nu in ENDPOINTS:
            for u in (1, 0.85, 0.7):
                for other in (0, 2, 5):
                    for target in (350, 400):
                        m, cap = cap_budget(material, nu, u, other, target)
                        yield name, nu, u, other, target, m, cap, cap > 0, cap / m if cap > 0 else ""


def candidate():
    # Matched mass, same net inventory as a homogeneous LixSi comparator.
    yield ("cap_mg", "core_mg", "mean_x", "nu", "ideal_mAh", "min_utilization_for_3p3",
           "ratio_if_85pct", "ratio_if_57mg_transfer", "Wh_kg_at_3p6", "V_for_400",
           "Wh_kg_after_5mg")
    for w in (0, 0.25, 0.5, 1, 2):
        ncore = (10 - w) / (SI + LI)
        ncap = w / (SI + 4.2 * LI)
        x = (ncore + 4.2 * ncap) / (ncore + ncap)
        for nu in ENDPOINTS:
            ideal = (10 - w) * net(hosts(1), nu) / 1000 + w * net(hosts(4.2), nu) / 1000
            # Apparent whole-electrode uptake fraction of the largest Ham S11a arm,
            # assuming all charge is host storage. This is a demand-limited ratio.
            transfer = (521 - 124) * 12 / 451 * 3.141592653589793 / 4 / ((nu - 1) * F * 0.005 / SI)
            yield (w, 10 - w, x, nu, ideal, 19.8 / ideal, 0.85 * ideal / 6,
                   transfer * ideal / 6, 21600 / 53.5, 400 * 53.5 / 6000, 21600 / 58.5)
