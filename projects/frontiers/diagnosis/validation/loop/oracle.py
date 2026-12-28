"""Independent optional mixed-integer oracle for the 11-marker switching test.

A common unknown conductance and a common nonnegative active coefficient.
This study uses SciPy HiGHS, never needed for the exact rational certificates.
"""
import argparse
from pathlib import Path
from audit import source


def solve(arr,k,gmin,gmax,cap=None,debug=False):
    import numpy as np
    from scipy.optimize import milp, Bounds, LinearConstraint
    if any(x.l!=x.h or x.a!=x.b or x.u!=x.v for x in arr):
        raise ValueError('central points only')
    q,j,p=np.array([(float(x.l),float(x.a),float(x.u)) for x in arr]).T
    dj=np.diff(j)
    n=len(q)
    if not (0<gmin<=gmax and min(dj)>0 and min(p)>0 and np.ptp(p)>0 and k>=0):
        raise ValueError('need ordered markers and a positive varying regressor')
    # Always off gives E <= ptp(q)/2. Subtract two data equations. If all
    # on use min/max p. If mixed use one on and one off. If all off take h=0.
    M=(2*np.ptp(q)+gmax*np.ptp(j))/min(min(p),np.ptp(p))
    dim=5*n+1
    e,g,h,*extra=np.eye(dim)
    z=extra[:n]
    w=extra[n:2*n]
    s=extra[2*n:3*n]
    up=extra[3*n:4*n-1]
    down=extra[4*n-1:]
    bounds=Bounds([0,gmin,0]+[-np.inf]*n+[0]*(4*n-2),
                  [np.inf,gmax,M]+[np.inf]*n+[M]*n+[1]*(3*n-2))
    lines=[]
    def add(a,lo=-np.inf,hi=np.inf):
        lines.append((a,lo,hi))
    add(sum(up)+sum(down),hi=k)
    if cap is not None:
        add(h-cap*g,hi=0)
    for i in range(n):
        # Exact linearization w = h*s.
        add(w[i]-M*s[i],hi=0)
        add(w[i]-h,hi=0)
        add(w[i]-h-M*s[i],lo=-M)
        add(z[i]+p[i]*w[i]-e,hi=q[i])
        add(z[i]+p[i]*w[i]+e,lo=q[i])
        if i==n-1:
            continue
        add(s[i+1]-s[i]-up[i]+down[i],0.,0.)
        # Each direction can fire once in a gap. Either one or both
        # relax the integral continuously. Otherwise force the active state.
        d=z[i+1]-z[i]
        add(d,lo=0)
        add(d-dj[i]*g,hi=0)
        a=gmax*dj[i]
        add(d-a*(s[i]+up[i]),hi=0)
        add(d-dj[i]*g-a*(s[i]-down[i]),lo=-a)
    mat,l,u=zip(*lines)
    res=milp(e,integrality=[0]*(3+2*n)+[1]*(3*n-2),bounds=bounds,
             constraints=LinearConstraint(mat,l,u),options={'mip_rel_gap':1.e-9})
    if not res.success:
        raise ValueError(res.message)
    x=res.x
    if debug:
        print('g',g@x,'h',h@x,'states',''.join(str(round(t@x)) for t in s))
    return res.fun,g@x,h@x


def study(debug=False):
    for time in [False,True]:
        arr=source(clock=time)
        last=float('inf')
        for k in range(11):
            e,g,h=solve(arr,k,1000/31.5,1000/28.5,debug=debug)
            if e>last+2.e-5:
                raise ValueError(k)
            if k==1:
                from audit import enum_one,GMIN
                bound=min(x[2] for x in enum_one(arr,GMIN))
            elif k==9:
                from audit import nine
                bound=nine(arr)[0]
            elif k==10:
                bound=0
            else:
                bound=None
            if bound is not None and abs(e-float(bound))>2.e-5:
                raise ValueError((k,bound,e))
            last=e
            print('clock' if time else 'meter',k,'%.8f %.7f %.7f'%(e,g,h),flush=True)
            yield int(time),k,e


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--debug',action='store_true')
    p.add_argument('--write',action='store_true')
    a=p.parse_args()
    path=Path(__file__).with_name('milp.csv')
    data=list(study(a.debug))
    if a.write:
        path.write_text('clock,budget,error_mAh\n'+''.join(f'{t},{k},{e:.6f}\n' for t,k,e in data))
    else:
        import csv
        with path.open() as f:
            for row,(t,k,e) in zip(csv.DictReader(f),data,strict=True):
                if (int(row['clock']),int(row['budget']))!=(t,k) or abs(float(row['error_mAh'])-e)>2.e-5:
                    raise ValueError(row)


if __name__=='__main__':
    main()
