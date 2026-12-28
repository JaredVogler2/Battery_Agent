"""Does Ying Table S2 close under an idealized W substitution and Li vacancy model?"""
from itertools import combinations
import numpy as np
from wash import icp

K=.540
METALS=('Mn','Ni','Co')
SITES={'Mn_only':('Mn',),'any_TM':METALS}
PENALTY={'Li':(2,4,3),'Co':(0,0,1),'Ni':(0,1,0)}
TRACERS={'Li_only':('Li',),'three':('Li','Ni','Co'),'metals':('Ni','Co')}


def center():
    p=icp()['pristine']
    for name,t in list(icp().items())[1:]:
        w=t['W']
        s=1+w/K
        # No gain/loss of TM sites, all W-for-Mn, compensate by two removed Li.
        out=dict(sample=name,Mn_relative_after=1/s,W_per_initial=w/s,
            Li_removed_naive_per_W=(p['Li']-t['Li'])/w,
            apparent_Li_removed_per_W=(s*p['Li']-t['Li'])/w,
            NiCo_ratio_shift_pct=100*(t['Ni']*p['Co']/(p['Ni']*t['Co'])-1))
        for k in ('Li','Ni','Co'):
            expected=p[k]*s-(2*w if k=='Li' else 0.)
            out[f'{k}_normalized_expected']=expected
            out[f'{k}_normalized_reported']=t[k]
            out[f'{k}_residual_per_initial']=(t[k]-expected)/s
        # With x = fraction W replacing Mn, predicting charge only gives
        # (L0-L1)/w + x L0/K in [3-x, 4-2x] for remaining Co- and Ni-sites.
        r=(p['Li']-t['Li'])/w
        out['Li_only_mixed_Mn_fraction_min']=max(0.,(3-r)/(1+p['Li']/K))
        out['Li_only_mixed_Mn_fraction_max']=min(1.,(4-r)/(2+p['Li']/K))
        yield out


def halfspaces(t,eps,rounded,model,which):
    """A v <= b for nonnegative replacement amounts v per final normalized formula."""
    p=icp()['pristine']
    def band(r,key):
        err=eps*r[key]+rounded*(.00005 if key=='W' else .0005)
        return r[key]-err,r[key]+err
    use=[METALS.index(k) for k in SITES[model]]
    cols=len(use)
    a,b=list(-np.eye(cols)),[0.]*cols
    low,high=band(t,'W')
    a.extend([-np.ones(cols),np.ones(cols)])
    b.extend([-low,high])
    for key in TRACERS[which]:
        lo0,hi0=band(p,key)
        lo1,hi1=band(t,key)
        losses=np.array(PENALTY[key],float)
        mn=np.array([1.,0.,0.])
        # Intersection of [(1+m/K) lo0 - losses.v, (1+m/K) hi0 - losses.v]
        # with [lo1,hi1] imposes two linear constraints since m >= 0.
        a.extend([(lo0/K*mn-losses)[use],(losses-hi0/K*mn)[use]])
        b.extend([hi1-lo0,hi0-lo1])
    return np.array(a),np.array(b)


def feasible(a,b):
    # Nonempty bounded polytope has a vertex. Enumerate full-rank active row sets.
    rows,dim=a.shape
    idx=np.array(list(combinations(range(rows),dim)))
    mat=a[idx]
    det=np.linalg.det(mat)
    ok=abs(det)>1.e-10
    vertices=np.linalg.solve(mat[ok],b[idx[ok],None]).reshape((-1,dim))
    score=np.max(vertices@a.T-b,axis=1)
    return bool(min(score)<=1.e-11)


def threshold(t,rounded,model,which):
    def allowed(eps):
        return feasible(*halfspaces(t,eps,rounded,model,which))
    lo,hi=0.,.15
    if allowed(lo):
        return 0.
    if not allowed(hi):
        raise ValueError("upper bound")
    for _ in range(38):
        mid=(lo+hi)/2
        if allowed(mid):
            hi=mid
        else:
            lo=mid
    return hi


def screen():
    for name,t in list(icp().items())[1:]:
        for rounded in (0,1):
            for model in SITES:
                for which in TRACERS:
                    e=threshold(t,rounded,model,which)
                    yield dict(sample=name,add_half_digit=rounded,sites=model,
                        constraints=which,minimum_symmetric_error_pct=100*e)


def independent_solver():
    """Optional HiGHS cross-check of the vertex enumerator around each threshold."""
    from scipy.optimize import linprog
    inputs=icp()
    count=0
    for row in screen():
        for shift in (-1.e-5,1.e-5):
            e=row['minimum_symmetric_error_pct']/100+shift
            if e<0:
                continue
            a,b=halfspaces(inputs[row['sample']],e,row['add_half_digit'],
                           row['sites'],row['constraints'])
            result=linprog(np.zeros(a.shape[1]),A_ub=a,b_ub=b,method='highs',
                           options=dict(primal_feasibility_tolerance=1.e-9))
            if result.status not in (0,2) or result.success!=feasible(a,b):
                raise ValueError('linear program discrepancy')
            count+=1
    return count


if __name__=='__main__':
    print(independent_solver(),"trial tolerances reproduced with HiGHS")
