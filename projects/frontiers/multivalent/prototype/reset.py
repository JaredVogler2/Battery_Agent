"""Size of an unobserved sink that would exhaust the V-only shortfall."""
import csv
from pathlib import Path
import sys
from inventory import Q

HERE = Path(__file__).resolve().parent


def calculate():
    with (HERE/'cycles.csv').open() as f:
        data = list(csv.DictReader(f))
    r = o = 0
    yield ['cycle','active_h_to_reduction','peak_mAh_g','counter_net_C_2mg',
           'excess_mAh_g','mean_hidden_uA_2mg','constant_sink_needed_so_far_uA']
    worst = 0
    for row in data:
        r += float(row['reduction'])
        h = (r+o)*25/Q
        peak = r-o
        excess = max(0,peak-5*Q)
        hidden = 2*excess/h
        worst = max(worst,hidden)
        yield [row['cycle']]+[f'{x:.7f}' for x in
                             (h,peak,peak*.002*3.6,excess,hidden,worst)]
        o += float(row['oxidation'])


if __name__=='__main__':
    csv.writer(sys.stdout,lineterminator='\n').writerows(calculate())
