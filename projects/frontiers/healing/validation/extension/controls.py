"""Controls on sensitivity, denominator choice, and changing signal response."""
from inventory import CL, CS, WANG_CAM
from sequence import scenarios
from rates import markers
from common import records
from energy import ji_negative, metric
from math import pi


def nmr():
    yield ("figure", "feature", "CV", "early_OCV", "late_OCV", "post",
           "drop_in_OCV", "drop_CV_to_late", "drop_CV_to_post", "fraction_before",
           "fraction_low_3px","fraction_high_3px","fraction_low_5px",
           "fraction_before_if_reference")
    for label in ("S11c","S12c"):
        obs = [x for x in records("nmr_readings") if x["figure"] == label]
        spacing = float(obs[0]["pixels_per_1e11"])
        def levels(key):
            return [((float(x["y0"])-float(x[key]))/spacing) if x[key] else None for x in obs]
        reference = levels("electrolyte_row")
        for key in ("plated_row", "ring_top_plus5", "disordered_row", "electrolyte_row"):
            a,b,c,d = levels(key)
            stats = [""]*6
            if d is not None and key != "electrolyte_row":
                ref = (a/reference[0]-c/reference[2])/(a/reference[0]-d/reference[3])
                stats = [a-d] + [(a-c+err/spacing)/(a-d) for err in (0,-6,6,-10)] + [ref]
            yield label,key,a,b,c,d or "",b-c,a-c,*stats


def discrimination():
    """How much deviation outside the slow comparator bracket erases a sign?"""
    yield ("px","Si_mean_1C","treated_mean_1C","Si_return_low","treated_before_high",
           "relative_baseline_change_to_tie","symmetric_mAh_g_to_tie")
    for e in (0, 3, 5, 7):
        a,b = [list(markers(name,e)) for name in ("Si","treated")]
        ref, pre = a[20][1], b[4][2]
        top = sum(x[2] for x in a[15:20])/5
        bottom = sum(x[1] for x in b[15:20])/5
        # bottom/(pre+h) = top/(ref-h), or equal relative errors around bounds
        numer = bottom*ref-top*pre
        yield e,top,bottom,ref,pre,numer/(bottom*ref+top*pre),numer/(bottom+top)


def recovery():
    yield ("case", "total_mg_cm2", "mass_minus_allowance", "release", "access",
           "Li_min_mg_cm2","Li_max_mg_cm2","widest_Li_error_ug_8mm",
           "frozen_ratio_pass", "first_charge_ceiling_fixed_mAh_cm2",
           "required_reserve_fixed_mAh_per_mgSi")
    _, q, d = next(x for x in scenarios() if x[0]=="outer")
    for m in (.85,.935):
        for error in (0,.01,.025):
            for release in (.90,.95):
                for use in (.85,.95):
                    lo = d/(CL*release)
                    hi = ((m-error)*CS-1.05*q/use)/(CL+CS)
                    fixed = (m-error)/11
                    yield ("outer",m,error,release,use,lo,hi,
                           1000*pi*.4**2*max(0.,hi-lo)/2,
                           lo <= fixed <= hi, (10*fixed*CS-fixed*CL)*use/1.05,
                           d/(fixed*10))


def late():
    yield ("x", "Q_mAh_cm2", "Q_max", "V_needed_no_separator", "Wh_kg_ceiling",
           "Wh_kg_ceiling_stress", "max_other_mg_cm2_even_at_4p1_stress",
           "retention_vs_first", "retention_vs_started")
    m = 40 + ji_negative(40,2)[1]
    rows = list(records("late_readings"))
    q0, qs = (float(x["capacity_mAh_cm2"]) for x in rows[:2])
    for x in rows:
        q = float(x["capacity_mAh_cm2"])
        high = (414-float(x["row"])+4)*6/274
        yield (x["x"],q,high,.3*m/q,4100*q/m,4100*high/m,
               4100*high/300-m,q/q0,q/qs)


def active_fraction():
    yield ("source","current_mA_cm2","NP","other_mg_cm2",
           "min_frac_at_low","min_frac","min_frac_at_high","Wh_kg_at_80",
           "Wh_kg_at_80_low","Wh_kg_at_80_high")
    for r in records("profiles"):
        if not r["source"].startswith("Ji"):
            continue
        pos = 40 if r["source"] == "Ji_6E" else 115
        cam = .7*pos
        for ratio in (2,3):
            for other in (0,5,10):
                fixed = ji_negative(pos,ratio)[1]+other
                e = metric(r)
                f = [cam/(cam*v/300-fixed) if cam*v>300*fixed else "inf" for v in e]
                yield (r["source"], r["rate"], ratio,other,*f,
                       *(e[i]*cam/(cam/.8+fixed) for i in (1,0,2)))



def margins():
    from energy import redesign
    for n,r in enumerate(redesign()):
        if n == 0:
            columns = r
            yield ("source", "rate", "max_other_4p4_mg_cm2", "Wh_kg_CAM_shift_to_tie",
                   "extra_mV_all_Q_to_tie", "CAM_fraction_to_tie_at_same_mass",
                   "alternate_max_if_axis_80_mg")
            continue
        x = dict(zip(columns,r))
        if x["source"] != "Ji_6F" or x["assumption"] != "return_4p4":
            continue
        profile = next(row for row in records("profiles")
                       if row["source"]==x["source"] and row["rate"]==x["rate"])
        hi_charge = float(profile["out_mAh_g"])+float(profile["dq_mAh_g"])
        d = x["shortfall_vs_budget"]*300/80.5
        positive_plus_margin = 115+x["max_fixed_mg_cm2"]
        yield (x["source"],x["rate"],x["max_fixed_mg_cm2"],d,1000*d/hi_charge,
               .7*(115+x["other_budget_mg_cm2"])/positive_plus_margin,
               positive_plus_margin*80/80.5-115)
