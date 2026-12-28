"""Energy on different mass boundaries and the fixed-layer crossover."""
from math import pi
from common import records
from inventory import CL, WANG_CAM


def ji_negative(positive, np_ratio, prelithiation=.2):
    """Approximate N/P convention reported by Ji et al. mg/cm²."""
    if not (positive > 0 and np_ratio >= 0 and 0 <= prelithiation <= 1):
        raise ValueError("mass inputs")
    si = positive*.7*150*np_ratio/3600
    composite = si/.6
    extra_li = si*3.6*prelithiation/CL
    return si, composite + extra_li


def metric(row):
    return tuple(float(row[k]) for k in ("low_Wh_kg_CAM", "Wh_kg_CAM", "high_Wh_kg_CAM"))


def mass_cases(row):
    source = row["source"]
    if source.startswith("Wang"):
        cam = WANG_CAM
        pellet = 200/(pi*.4**2)
        if row["anode"] == "Si":
            yield "pristine", cam, .85, pellet
        else:
            for name, neg in [("all", .85), ("Si_only", .935)]:
                yield name, cam, neg, pellet
    else:
        pos = 40 if source == "Ji_6E" else 115
        for ratio, preload in [(2, .2), (3, .2), (2, 0)]:
            _, neg = ji_negative(pos, ratio, preload)
            yield f"NP{ratio}_pre{int(preload*100)}", .7*pos, neg, 80/(pi*.5**2)


def energy():
    yield ("source","anode","rate","mass_case","CAM_mg_cm2","Qout_mAh_cm2",
           "energy_mWh_cm2","electrodes_mg_cm2","electrode_Wh_kg_low",
           "electrode_Wh_kg","electrode_Wh_kg_high","pellet_mg_cm2",
           "including_pellet_Wh_kg","max_extra_mg_cm2_for300_low",
           "max_extra_mg_cm2_for300","max_extra_mg_cm2_for300_high",
           "max_extra_mg_cm2_for400_high")
    for row in records("profiles"):
        for key, cam, neg, pellet in mass_cases(row):
            q = float(row["out_mAh_g"])*cam/1000
            x = [e*cam for e in metric(row)]
            m = cam/.7+neg
            yield (row["source"], row["anode"], row["rate"], key, cam,
                   q, x[1]/1000, m, *(e/m for e in x), pellet, x[1]/(m+pellet),
                   *(e/300-m for e in x), x[2]/400-m)


def comparisons():
    yield ("control", "treated","rate_C","delta_mAh_g_CAM","delta_mean_V",
           "Wh_kg_CAM_gain","gain_pct","gain_low_pct","gain_high_pct","mass_gain_pct",
           "mass_gain_low_pct","mass_gain_high_pct","energy_per_equal_Q_gain_pct")
    data = {(x["source"],x["anode"],float(x["rate"])): x for x in records("profiles")}
    cases = [("Wang_S8", "Wang_S8", .05), ("Wang_5a", "Wang_5a", .1)]
    cases.extend(("Wang_S9", "Wang_5f", r) for r in (.1, .2, .5, 1))
    for c, t, rate in cases:
        a, b = data[c,"Si",rate],data[t,"treated",rate]
        u, v = metric(a), metric(b)
        gain = [v[i]/u[2-i] for i in range(3)]
        mass = (WANG_CAM/.7+.85)/(WANG_CAM/.7+.935)
        dq = float(b["out_mAh_g"])-float(a["out_mAh_g"])
        va, vb = float(a["mean_V"]),float(b["mean_V"])
        yield (c, t, rate, dq, vb-va, v[1]-u[1],
               *[100*(gain[i]*k-1) for k in (1., mass) for i in (1,0,2)],
               100*(vb/va-1))


def crossover(e1, m1, e2, m2):
    """Equal energy per mass with one common added mass per face."""
    if min(e1, m1, e2, m2) <= 0 or e2 <= e1:
        raise ValueError("need greater areal energy on second face")
    return (e1*m2-e2*m1)/(e2-e1)


def crossovers():
    yield ("match", "corner", "medium_current", "thick_current", "medium_mWh_cm2",
           "thick_mWh_cm2", "medium_electrode_mg_cm2", "thick_electrode_mg_cm2",
           "extra_mg_per_face_at_tie", "medium_faces", "medium_time_h", "thick_time_h")
    d = {(r["source"],float(r["rate"])):r for r in records("profiles")}
    large = d["Ji_6F", 1.2]
    # Per-face figures. Equal-area stacks with a different number of
    # electrodes have the same energy/mass ratio as their individual faces.
    for match, n, r in [("neighboring_per_g",1,.42), ("same_area",1,1.2),
                        ("parallel_pair",2,.6)]:
        for corner in ("lower", "central", "upper"):
            if match == "neighboring_per_g" and corner == "upper":
                continue  # need an upper bound at an unmeasured smaller current
            if match != "neighboring_per_g" and corner == "central":
                continue  # no interpolation over a missing current
            rate = (r if match == "neighboring_per_g" else
                    {1.2: (.84, 2.1), .6: (.42, .84)}[r][corner == "lower"])
            med = d["Ji_6E", rate]
            i = {"lower":0, "central":1, "upper":2}[corner]
            e1, e2 = metric(med)[i]*.028, metric(large)[2-i]*.0805
            p1 = [3, 2.5, 2][i]
            p2 = 5-p1
            m1 = 40+ji_negative(40,p1)[1]
            m2 = 115+ji_negative(115,p2)[1]
            time1, time2 = "", ""
            if corner == "central":
                time1 = float(med["out_mAh_g"])*.028/r
                time2 = float(large["out_mAh_g"])*.0805/1.2
            yield (match, corner, rate, 1.2, e1, e2, m1, m2, crossover(e1,m1,e2,m2),
                   n, time1, time2)


def np_target():
    yield ("source", "current_mA_cm2", "max_gross_NP_for_300_low", "max_gross_NP_for_300",
           "max_gross_NP_for_300_high", "max_gross_NP_even_free_Li_high",
           "preload_fraction", "min_gross_NP_for_1p05", "low_inward_ratio_at_NP2")
    for row in records("profiles"):
        if not row["source"].startswith("Ji"):
            continue
        # One unit of nominal N/P per mg of positive composite
        cost = ji_negative(1.,1.)[1]
        free = ji_negative(1.,1.,0.)[1]
        limits = [(.7*e/300-1)/cost for e in metric(row)]
        optimistic = (.7*metric(row)[2]/300-1)/free
        # Additional engineering test at a common 3.75 endpoint, 95% use.
        from inventory import CS
        xx = 150/3600*(CS*1000-.2*3600)*.95
        # Directed charge-end envelope, independently of discharge energy.
        q = float(row["in_mAh_g"])+float(row["dq_mAh_g"])+.3
        yield (row["source"], row["rate"], *limits, optimistic, .20, 1.05*q/xx, 2*xx/q)



def redesign():
    """Optimistic upper limits on every mass outside the two electrodes.

    The return-only rows weaken the host condition to reversible inventory
    alone, including a high endpoint stress. They do not count or infer
    irreversible products, interphase, cathode side current or deposited metal.
    """
    from inventory import CS
    target, fixed = 300., 5/(pi*.5**2)
    yield ("source","anode","rate","CAM_mg_cm2","assumption","min_negative_mg_cm2",
           "max_fixed_mg_cm2","max_fixed_if_uncoupled","other_budget_mg_cm2",
           "shortfall_vs_budget","outside_host_min_mAh_cm2")
    for r in records("profiles"):
        if r["anode"] == "Si":
            continue
        positive = {"Ji_6E":40., "Ji_6F":115.}.get(r["source"], WANG_CAM/.7)
        cam = positive*.7
        energy_room = metric(r)[2]*cam/target-positive
        qd = float(r["out_mAh_g"])
        # The charge endpoint can exceed the discharge by up to
        # 54 mAh/g. Add 0.30 mAh/g outward for its separate endpoints.
        dx = float(r["dq_mAh_g"])
        qc_low = (float(r["in_mAh_g"])-dx-.30)*cam/1000
        for kind, cap in [("return_4p4", CS*4.4/3.75), ("return_3p75", CS),
                          ("input_ideal", CS), ("input_95", CS*.95/1.05),
                          ("input_nitride", (CS-.72)*.95/1.05/(1/.6+.72/CL))]:
            returned = kind.startswith("return")
            if kind == "input_nitride" and r["source"] not in ("Ji_6E","Ji_6F"):
                continue
            lo = (qd-dx)*cam/1000 if returned else qc_low
            max_fixed = energy_room - lo/cap
            # A shift of every voltage by -target/(1000 cap) leaves
            # the integrand nonnegative. Apply the same upper step sum.
            coupled = max_fixed-2*dx*cam/(1000*cap) if returned else max_fixed
            outside = ""
            if returned and energy_room >= fixed:
                outside = max(0., (fixed-coupled)*cap)
            yield (r["source"], r["anode"], r["rate"], cam, kind, lo/cap, coupled,
                   max_fixed, fixed, max(0., fixed-coupled), outside)
