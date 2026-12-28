"""Independent LP and mixed-integer checks on the measured histories.

SciPy and NumPy required for this optional verification only. Reads frozen
tables. No source data, network, or derivation code for solving the intervals.
"""
import csv
import numpy as np
from scipy.optimize import linprog,milp,LinearConstraint,Bounds
from source import HERE
from study import records,bounds
from schedule import cui_data,cui_steps


def read(name):
    with (HERE/(name+'.csv')).open() as f:
        return list(csv.DictReader(f))


def incidence(n):
    out=np.zeros((n,n+1))
    for k in range(n):
        out[k,k:k+2]=(-1.,1.)
    return out


def solve_lp(steps,cap,limited,sign):
    n=len(steps)
    delta=incidence(n)
    up=np.asarray([x.high for x in steps])
    rows=np.column_stack((delta,[x.vmin for x in steps]))
    if limited:
        up=np.r_[up,[x.sink-x.low for x in steps]]
        rows=np.vstack((rows,np.column_stack((-delta,[-x.vmax for x in steps]))))
    goal=np.zeros(n+2)
    goal[-1]=sign
    result=linprog(goal,A_ub=rows,b_ub=up,
                   bounds=[(0.,cap)]*(n+1)+[(0.,None)],method='highs')
    if result.status==2:
        return None
    if not result.success:
        raise ValueError(result.message)
    return result.x[-1]


def integer_check(steps,cap,base):
    n=len(steps)
    delta=incidence(n)
    m=n//2
    flag=np.zeros((n,m))
    for k,x in enumerate(steps):
        flag[k,k//2]=(110.-base)*x.vmax
    lo=np.array([r.low-r.sink-base*r.vmax for r in steps])
    hi=np.array([r.high for r in steps])
    a=np.block([[delta,np.zeros_like(flag)],[-delta,-flag]])
    costs=np.r_[np.zeros(n+1),np.ones(m)]
    upper=np.r_[np.full(n+1,cap),np.ones(m)]
    result=milp(costs,integrality=costs,bounds=Bounds(0.,upper),
                constraints=LinearConstraint(a,-np.inf,np.r_[hi,-lo]),
                options={'mip_rel_gap':0.})
    if not result.success:
        raise ValueError(result.message)
    return result.fun


def verify():
    discrepancies=[]
    count=0
    calce={(int(r['cell']),int(r['pos'])):r for r in read('limits')}
    for m,rows,_ in records():
        if not m['eligible']:
            continue
        steps=[bounds(r) for r in rows]
        row=calce[int(m['cell']),int(m['pos'])]
        for limited,sign,field in [(False,-1,'upper_mS'),(True,1,'max_sink_lower_mS')]:
            answer=solve_lp(steps,1320.,limited,sign)
            discrepancies.append(abs(answer-float(row[field])))
            count+=1
    cui=cui_data()
    conflicts=0
    for row in read('schedule'):
        if float(row['cap_factor'])!=1.2 or float(row['resistor_error']) or float(row['extra_mAh']):
            continue
        if row['grid']!='phase':
            continue
        steps=[x for x,c in cui_steps(cui[int(row['cell'])])]
        cap=2880. if '523' in row['group'] else 3240.
        for limited,sign,field in [(False,-1,'high'),(True,1,'low')]:
            answer=solve_lp(steps,cap,limited,sign)
            count+=1
            if answer is None:
                if not limited or int(row['ceiling_ok']):
                    raise ValueError('LP conflict')
                conflicts+=1
            else:
                if limited and not int(row['ceiling_ok']):
                    raise ValueError('LP allowed incompatible history')
                discrepancies.append(abs(answer-float(row[field])))
    integers=[]
    for row in read('events'):
        if (float(row['factor'])!=1.2 or float(row['extra_mAh']) or float(row['base'])!=11.):
            continue
        steps=[x for x,c in cui_steps(cui[int(row['cell'])],'anonymous')]
        cap=2880. if '523' in row['group'] else 3240.
        value=integer_check(steps,cap,11.)
        integers.append(abs(value-int(row['minimum'])))
    if (count,conflicts,len(integers))!=(236,12,55) or max(discrepancies+integers)>1.e-6:
        raise ValueError('independent solver disagreement')
    print('LP cases',count,'infeasible',conflicts,'max absolute difference',max(discrepancies))
    print('MILP event counts',len(integers),'max absolute difference',max(integers))


if __name__=='__main__':
    verify()
