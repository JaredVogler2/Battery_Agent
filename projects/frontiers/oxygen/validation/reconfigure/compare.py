"""Offline matched comparisons. All voltage-dependent inputs from records.py."""
from argparse import ArgumentParser
from alternatives import alternatives, isolation
from flexibility import limits
from routing import (read, check, outputs, electrical, material, balanced,
                     STATES, COPPER, I, RESERVE, DEVICE_G)

LENGTH_M = .050
WIRE_MOHM = .4
COMMON_CELL_G = 750.   # scenario, no Song mass measurement


def cases():
    for r in read("inputs"):
        n = int(r["N"])
        x = [float(r["stage%d_Ah"%j]) for j in range(1,5)]
        peer = float(r["best_below_Wh"])+float(r["best_above_Wh"])
        yield int(r["cycle"]), n, x, float(r["cell_Wh"]), float(r["tail16_Wh"]), peer


def delivered():
    yield ("cycle","N","A","Tj_C","parallel_scale","devices","max_path_drop_V",
           "bus_peak_A","ohmic_net_Wh","extra_Wh","output_Wh","vs98_16S_Wh",
           "vs99_16S_Wh","vs98_best_Wh","vs99_best_Wh","net_tail_eff_break_even",
           "max_additional_W_99","mass_change_g_99","mass_change_g_98",
           "assumed_devices_plus_copper_g","max_other_g_98","max_other_g_99")
    for k,n,x,e,t,peer in cases():
        costs,_ = balanced(n)
        nominal = n*RESERVE*e
        ref_hardware = 345*n/120
        ref_g = n*COMMON_CELL_G+ref_hardware
        for current in (I,13.497):
            for row in read("device"):
                temp = int(row["Tj_C"])
                r = float(row["rounded_case_mohm"])
                for mult in (1,2):
                    loss,extra,count = electrical(n,x,r,mult,current,WIRE_MOHM)
                    maximum = max(costs)*(2*r+WIRE_MOHM)*.001*current/mult
                    delivered = nominal-loss-extra
                    def gain(eta,vol):
                        return n*RESERVE*vol*(1-eta)-loss-extra
                    def added(eta):
                        return ref_g*gain(eta,peer)/(nominal-n*RESERVE*peer*(1-eta))
                    grams = DEVICE_G*count+count/2*COPPER*LENGTH_M**2/(WIRE_MOHM*.001)
                    yield (k,n,current,temp,mult,count,maximum,n/STATES[n][0]*current,
                           loss,extra,delivered,gain(.98,t),gain(.99,t),
                           gain(.98,peer),gain(.99,peer),
                           1-(loss+extra)/(n*RESERVE*peer),gain(.99,peer)*current/sum(x),
                           added(.99),added(.98),grams,ref_hardware+added(.98)-grams,
                           ref_hardware+added(.99)-grams)


def hardware():
    yield ("cycle","N","Tj_C","eta","g_device","bank_m","available_Wh",
           "device_coefficient_Wh","copper_coefficient_Wh_g","devices_needed_relaxed",
           "min_g_for_Wh","optimal_g_for_both","min_displaced_g_for_both",
           "nonrouting_margin_g","ref_mass_per_cell_g")
    for k,n,x,e,t,peer in cases():
        if k!=5:
            continue
        for temperature,r in ((25,1.5),(100,2.2)):
            for eta in (.98,.99):
                ref_g = n*COMMON_CELL_G+345*n/120
                lam = RESERVE*n*(e-(1-eta)*peer)/ref_g
                budget = RESERVE*n*(1-eta)*peer-electrical(n,x,r,1)[1]
                for chip in (.5,DEVICE_G,1.,1.5):
                    for length in (.02,.05,.10):
                        a,b,minimum,opt,req = material(n,x,r,chip,length,budget,lam)
                        yield (k,n,temperature,eta,chip,length,budget,a,b,a/budget,
                               minimum,opt,req,345*n/120-req,ref_g/n)


def mismatch_voltage():
    yield ("N","series","parallel","r_cell_mohm","path_mohm","target_pct",
           "max_string_range_mV","max_cell_independent_mV",
           "max_path_R_deviation_pct","excess_A_at_1mV",
           "excess_A_grouped_1mV_zero_mean","max_weight_spread_1pct_mV")
    for n,z in STATES.items():
        for j,s in enumerate(z):
            p = n//s
            path = (2*2.2+WIRE_MOHM)*balanced(n)[0][j]
            for rc in (.5,1.,2.):
                total = rc*s+path
                eps = .01
                span = total*I*eps*p/(p-1)
                # For uniform path resistance and a pointwise zero-mean set
                # with signed prefix sums <= 1 mV, block sums are <= 2 mV.
                yield (n,s,p,rc,path,eps*100,span,span/(2*s),100*eps*p*total/(path*(2*(p-1)+eps*(p-2))),
                       2*s*(p-1)/(p*total),2/total,total*I*eps)


def main(write=False):
    for name,rows in {**outputs(),"delivery":delivered(),"hardware":hardware(),
                      "tolerance":mismatch_voltage(), "alternatives":alternatives(cases()),
                      "isolation":isolation(cases()), "flexibility":limits(cases())}.items():
        check(name,rows,write)


if __name__=="__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("--write",action="store_true")
    main(cli.parse_args().write)
