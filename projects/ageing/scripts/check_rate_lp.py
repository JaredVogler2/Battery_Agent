"""Optional independent HiGHS LP checks for A53, using explicit corrected means."""
import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix

from rate_visits import cohorts, PREFIXES, RATES
from voltage import table


def solve(sign,batch,pp):
    # Multiply voltages by y=1/abs(gamma). Variables 0,1 are y and
    # temperature allowance. The other variables are scaled corrected
    # means in K for each visit, rate and prefix. Include the y=0 limit.
    rhs,entries = [],[]

    def at_most(terms,b):
        entries.extend((len(rhs),k,v) for k,v in terms)
        rhs.append(b)

    n = 2
    for _,v in batch:
        if any(int(v[k]['bad_temp']) for k in RATES):
            continue
        low,mid,high = [float(v[k]['max_delta_A'])+.0240001 for k in RATES]
        left = (1.5-mid-low)/(4.5+high-low)
        right = (1.5+mid+low)/(4.5-high+low)
        for x in PREFIXES:
            a,b,c = n,n+1,n+2
            n += 3
            for j,k in enumerate(RATES,a):
                r = pp[v[k]['record'],x]
                tlo,thi = sorted(-sign*float(r[z]) for z in ('lo_C','hi_C'))
                at_most([(j,1),(0,-float(r['hi_V'])-1e-7),(1,-1)],thi+1e-7)
                at_most([(j,-1),(0,float(r['lo_V'])-1e-7),(1,-1)],-tlo+1e-7)
            at_most([(c,1),(a,-1)],0)
            at_most([(a,left-1),(b,1),(c,-left)],0)
            at_most([(a,1-right),(b,-1),(c,right)],0)
    rows,cols,data = zip(*entries)
    constraints = coo_matrix((data,(rows,cols)),shape=(len(rhs),n))
    goal = np.zeros(n)
    goal[1] = 1.
    fit = linprog(goal,A_ub=constraints,b_ub=rhs,bounds=[(0,None)]*2+[(None,None)]*(n-2),
                  method='highs',options={'primal_feasibility_tolerance':1e-9,
                                          'dual_feasibility_tolerance':1e-9})
    if not fit.success or min(fit.slack)<-1e-7:
        raise ValueError(fit.message)
    return fit.fun


def run():
    expected = {(r['cohort'],r['cell']):r for r in table('rates_threshold') if r['visit']=='all'}
    pp = {(r['record'],float(r['x_Ah'])):r for r in table('rates_prefix')}
    errors = []
    for name,cell,batch in cohorts(table('rates_audit')):
        if (name,cell) not in expected:
            continue
        for label,s in (('positive',1),('negative',-1)):
            value = solve(s,batch,pp)
            errors.append(abs(value-float(expected[name,cell][label+'_min_C'])))
    if len(errors)!=36 or max(errors)>1e-6:
        raise ValueError(errors)
    print('Verified 36 rate-temperature bounds using independent linear programs.')


if __name__=='__main__':
    run()
