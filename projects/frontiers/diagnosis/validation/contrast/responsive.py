"""Exact duty limits after profiling a static placement shift."""
import argparse
from math import inf,isfinite
from itertools import combinations,accumulate

from instrument import terms
from analysis import run,fmt,profiles,read,scale,truth
from occupancy import feasible,TOL
from shift import observations


def profile(lower,upper,caps,pl,pu,limit=inf):
    """Extremize span in independent bands after subtracting lambda times p.
    The template may vary independently by landmark in [pl,pu].
    Return minimum, maximum, achieving lambdas and trajectories, or None.
    """
    n=len(lower)
    if (n==0 or limit<0 or limit!=limit or len(caps)!=n-1
        or not all(len(q)==n for q in (upper,pl,pu))
        or any(not isfinite(a) for col in (lower,upper,caps,pl,pu) for a in col)
        or any(a>b for a,b in [*zip(lower,upper),*zip(pl,pu)])
        or any(c<0 for c in caps)):
        raise ValueError('invalid profile')
    t=list(accumulate(caps,initial=0.))
    low,high=inf,-inf
    for sign in (1,-1):
        # For u = abs(lambda), L[u]=lower-u*a and U[u]=upper-u*b.
        a,b=(pu,pl) if sign>0 else ([-x for x in pl],[-x for x in pu])
        left,right=0.,limit
        for i in range(n):
            for k in range(n):
                # lower[i]-a[i]*u <= upper[k]-b[k]*u + max(0,t[i]-t[k])
                gap=lower[i]-upper[k]-max(0.,t[i]-t[k])
                v=a[i]-b[k]
                if v>0:
                    left=max(left,gap/v)
                elif v<0:
                    right=min(right,gap/v)
                elif gap>TOL:
                    right=-inf
        if left>right+1e-10:
            continue
        pts={left}
        if isfinite(right):
            pts.add(max(left,right))
        # Include all extrema switches, with and without the prefix capacities.
        for i,k in combinations(range(n),2):
            for y,s in ((lower,a),(upper,b)):
                if s[i]==s[k]:
                    continue
                for prefix in (0.,t[i]-t[k]):
                    u=(y[i]-y[k]-prefix)/(s[i]-s[k])
                    if left<u<right:
                        pts.add(u)
        # On an unbounded last ray the span can still hit 0 or total.
        if not isfinite(right):
            for i in range(n):
                for k in range(n):
                    if a[i]!=b[k]:
                        for prefix in (0.,t[i]-t[k]):
                            u=(lower[i]-upper[k]-prefix)/(a[i]-b[k])
                            if u>left:
                                pts.add(u)
        for u in sorted(pts):
            l=[x-y*u for x,y in zip(lower,a)]
            h=[x-y*u for x,y in zip(upper,b)]
            path=feasible(l,h,caps)
            if path is None:
                raise ArithmeticError('profile infeasible at computed breakpoint')
            if path[0]<low:
                low,l_at,path_l=path[0],sign*u,path[2]
            if path[1]>high:
                high,h_at,path_h=path[1],sign*u,path[3]
    return (low,high,l_at,h_at,path_l,path_h) if low<=high+TOL else None


def experiments(raw):
    stress={}
    for r in read('stress'):
        stress[int(r['cell']),int(r['cycle']),float(r['level'])]=[
            float(r[k]) for k in ('d_min','d_max','j_min','j_max')]
    for meter in (True,False):
        rows=list(observations(raw,3.5,meter,True))
        for case in rows:
            c,n,g=case['cell'],case['cycle'],case['truth']
            x,y,j,d,p=terms(raw[c,n-1],raw[c,n],scale(c),4.,3.5,meter)
            T=g*(j[-1]-j[0])
            others=[r for r in rows if r['cell']!=c and r['cell']<53]
            E=max(r['required'] for r in others)
            modes=[('central',d,d,j,j)]
            extreme=(c,n) in ((46,22),(53,24))
            if extreme and meter:
                a,b=[[stress[c,k,m.level] for m in x] for k in (n-1,n)]
                modes.append(('outer',[u[0]-v[1] for u,v in zip(a,b)],
                              [u[1]-v[0] for u,v in zip(a,b)],
                              [v[2] for v in b],[v[3] for v in b]))
            for name,dl,du,jl,ju in modes:
                caps=[g*(b-a) for a,b in zip(jl,ju[1:])]
                den_low,den_high=g*(jl[-1]-ju[0]),g*(ju[-1]-jl[0])
                for tol in ([0.,.02,.05,.10,.20,.40] if extreme else [0.]):
                    for limit in ([inf,.12] if extreme else [inf]):
                        low,high=[a-E for a in dl],[b+E for b in du]
                        v=profile(low,high,caps,[q*(1-tol) for q in p],[q*(1+tol) for q in p],limit*g)
                        special=tol==0 and name=='central' and limit==inf
                        yield dict(cell=c,cycle=n,truth=g,method='meter' if meter else 'timing',
                            mode=name,relative_p=tol,max_abs_lambda_per_mS=limit,budget=E,
                            lower_simple=max(0.,2*(case['null_cost']-E)/T) if special else None,
                            upper_simple=min(1.,1-2*(case['required']-E)/T) if special else None,
                            minimum=max(0.,v[0]/den_high) if v else None,
                            maximum=min(1.,v[1]/den_low) if v else None,
                            at_lower=v[2] if v else None,at_upper=v[3] if v else None)


def report():
    return dict(duty=fmt(list(experiments(profiles()[0]))))


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--write',action='store_true')
    run(report(),p.parse_args().write)
