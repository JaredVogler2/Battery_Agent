"""Decompose terminal energy ratios across the high-load blocks."""
import csv
from collections import defaultdict
from itertools import product
from statistics import mean
from math import isclose
from compare import OUT, write


def factors(qin,qout,ein,eout):
    if min(qin,qout,ein,eout)<=0:
        raise ValueError('expected positive magnitudes')
    charge=qout/qin
    voltage=(eout/qout)/(ein/qin)
    if not isclose(charge*voltage,eout/ein,rel_tol=1e-12):
        raise ArithmeticError('energy identity')
    return charge,voltage


def split(a,b):
    c,v=a
    d,w=b
    q=(d-c)*(v+w)/2
    u=(w-v)*(c+d)/2
    if not isclose(q+u,d*w-c*v,abs_tol=1e-12):
        raise ArithmeticError('contrast')
    return 100*q,100*u


def compare(a,b):
    pairs=list(product(a,b))
    q,v=zip(*(split(x,y) for x,y in pairs))
    # The two possible orders of substitution give the interaction sensitivity.
    orders=[mean(100*(y[0]-x[0])*(x,y)[i][1] for x,y in pairs) for i in (0,1)]
    return dict(gap_pp=mean(q)+mean(v),charge_pp=mean(q),voltage_pp=mean(v),
                charge_first_pp=orders[0],charge_last_pp=orders[1],
                min_charge_pp=min(q),max_charge_pp=max(q),
                min_voltage_pp=min(v),max_voltage_pp=max(v))


def main():
    groups=defaultdict(list)
    with (OUT/'reference_cells.csv').open() as file:
        for row in csv.DictReader(file):
            key=row['model']+'_'+row['temp']
            q,d,e,w=(float(row[k]) for k in ('input_Ah','output_Ah','input_Wh','output_Wh'))
            c,v=factors(q,d,e,w)
            groups[key].append((c,v,e/q,w/d,q,d))
    summary=[]
    for key,records in sorted(groups.items()):
        assert len(records)==4
        c,v,x,y,qi,qo=zip(*records)
        summary.append(dict(group=key,charge_ratio=mean(c),voltage_ratio=mean(v),
                            mean_charge_V=mean(x),mean_discharge_V=mean(y),
                            efficiency=mean(i*j for i,j in zip(c,v)),
                            charge_ratio_plus_bias=mean(c)*1.01/.99,
                            charge_ratio_plus_bias_and_inventory=mean((1.01*d+1.8)/(.99*q)
                                for q,d in zip(qi,qo)) if key.startswith('Na_HE') else None))
    contrasts=[]
    for a,b in [('Na_HE_10','Na_HP_10'),('Na_HE_10','LFP_10'),('Na_HE_10','Na_HE_25'),
                ('Na_HE_20','Na_HE_25'),('Na_HE_35','Na_HE_45')]:
        contrasts.append(dict(start=a,end=b,**compare([r[:2] for r in groups[a]],[r[:2] for r in groups[b]])))
    write('energy_factors.csv',summary)
    write('energy_contrasts.csv',contrasts)


if __name__=='__main__':
    main()
