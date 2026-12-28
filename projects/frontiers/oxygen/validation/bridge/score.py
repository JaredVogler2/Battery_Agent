"""Orientation-independent table checks, transfer between profiles and stress cases."""
import argparse
from collections import defaultdict
from math import fsum
from evidence import save,read
from bounds import phi,group_bins


def transfer():
    rows = {int(r['cycle']):r for r in read("levels.csv")
            if r['levels']=='2' and float(r['branch_eta_pct'])==92.}
    levels = [float(z) for z in rows[5]['lifts_V'].split('|')]
    for cycle, w in group_bins(read("bins.csv")).items():
        # The two fixed lifts are on the conservative grid, so all cells are
        # assigned consistently. Charge exactly on a boundary may use less.
        d = [16*(i+1)/len(w) for i in range(len(w))]
        step = [levels[0] if u<=levels[0] else levels[1] for u in d]
        worst = fsum(a*phi(48-v,b,.92) for a,v,b in zip(w,d,step))
        best = float(rows[cycle]["minloss_lo_Wh"])
        gross = .98*(.02*sum(w)-worst)
        yield dict(cycle=cycle,first_V=levels[0],second_V=levels[1],
                   guaranteed_vs98_Wh=gross, regret_cap_Wh=.98*(worst-best))


def stress():
    refs = defaultdict(list)
    scores = defaultdict(list)
    for r in read('regulator.csv'):
        refs[int(r['cycle']),float(r['input_A'])].append(r)
    for file in ('routes.csv','pairs.csv'):
        for r in read(file):
            name = r['route'] if 'route' in r else r['first']+'_'+r['exchange']
            scores[int(r['cycle']),float(r['input_A']),name].append(r)
    for (n,i,name),routes in scores.items():
        rr=refs[n,i]
        vs98 = [float(r['vs98_Wh']) for r in routes]
        vs95 = [float(r['vs95_Wh']) for r in routes]
        vstd = [a-float(r['bypass_vs98_Wh']) for r in rr for a in vs98]
        exposure = .005*.98*float(rr[0]['tail_Wh'])
        watt = .2*float(rr[0]['whole_h'])
        yield dict(cycle=n,input_A=i,route=name,one_map_Wh=exposure,
            burden_Wh=watt,lo_vs95_Wh=min(vs95)-exposure-watt,
            hi_vs95_Wh=max(vs95)+exposure+watt,
            lo_vs98_Wh=min(vs98)-exposure-watt,hi_vs98_Wh=max(vs98)+exposure+watt,
            lo_vs_i9C_byp_Wh=min(vstd)-2*exposure-watt,
            hi_vs_i9C_byp_Wh=max(vstd)+2*exposure+watt,
            beat_i9C_if_more_W=-max(vstd)/float(rr[0]['whole_h']))


def choice():
    paired = defaultdict(dict)
    for r in read("pairs.csv"):
        key = (int(r['cycle']),float(r['input_A']),r['first'],r['plot'])
        paired[key][r['exchange']] = r
    for (n,i,first,plot),p in paired.items():
        delta = lambda col: float(p['1'][col])-float(p['0'][col])
        h = float(p['1']['hold5_s'])/3600
        saved = -.98*delta('settled_Wh')
        charge = .98*delta('idle_Wh')
        event = delta('events_Wh')
        yield dict(cycle=n,input_A=i,first=first,plot=plot,hold_s=3600*h,
            exchange_settled_saving_Wh=saved,hold_cost_Wh=charge,
            extra_transfer_Wh=event,exchange_gain_Wh=delta("vs98_Wh"),
            hold_W=charge/(.98*h),indifference_hold_W=(saved-event)/(.98*h))


def replay(write=False):
    for name,rows in (("transfer",transfer),("stress",stress),("choice",choice)):
        save(name+".csv",rows(),write)


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true")
    replay(p.parse_args().write)
    print("Two-level transfer, stress and standby comparisons checked.")
