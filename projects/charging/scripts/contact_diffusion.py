"""C77–78. Common finite blocking diffusion impedance for Niu et al. S19."""
import argparse
import csv
from fractions import Fraction as Q
from io import StringIO
from math import isqrt, pi
from pathlib import Path

import numpy as np
from scipy.optimize import minimize_scalar

from optical_controls import read_pairs, RESULTS

MODELS = ("slab", "sphere")
RATIOS = (1., 2., 3., 4., 5., 10., 20., 50., 100., 1000.)


def source(path):
    return next(rows for name, rows, _ in read_pairs(path) if name == "S19_enhanced_weak")


def kernel(x, geometry):
    """B(i omega T), where x = omega T. Small-argument series avoids cancellation."""
    u = 1j*np.asarray(x)
    if geometry == "constant":
        return np.ones_like(u)
    if geometry not in MODELS:
        raise ValueError(geometry)
    small = abs(u) < 1e-3
    z = np.sqrt(np.where(small, 1j, u))
    slab = z/np.tanh(z)
    if geometry == "slab":
        return np.where(small, 1+u*(1/3+u*(-1/45+u*2/945)), slab)
    return np.where(small, 1+u*(1/15+u*(-1/525+u*2/23625)), u/(3*(slab-1)))


def normalized(rows):
    f,x,y = np.asarray(rows).T
    return 2*pi*f, np.array([x/x.max(), y/y.max()])


def costs(a, den):
    """Exact per-arm L-infinity gain elimination for fixed denominators."""
    b = a*den
    return np.max((b[..., :, None]-b[..., None, :]) /
                  (den[..., :, None]+den[..., None, :]), axis=(-1,-2))


def fixed_times(w, a, geom, times, ratio):
    """Minimize over one RC time per batch row by crossing ordered pair costs.

    With ratio=None minimize the two arms independently. Check the order later.
    """
    base = kernel(np.asarray(times)[:, None, None]*w, geom)
    i,j = np.triu_indices(len(w),1)
    freq = w * np.array([1.,ratio if ratio else 1.])[:,None]
    arms = 1 if ratio else 2
    lo = np.zeros((len(times),arms,1))
    hi = np.ones_like(lo)
    for _ in range(44):
        s = (lo+hi)/2
        d = abs((1-s)*base + 1j*freq*s)
        v = a*d
        c = (v[...,i]-v[...,j])/(d[...,i]+d[...,j])
        axes = (1,2) if ratio else (2,)
        grow = c.max(axis=axes,keepdims=True) > -c.min(axis=axes,keepdims=True)
        lo,hi = np.where(grow,s,lo), np.where(grow,hi,s)
    tau = s/(1-s)
    err = costs(a, abs(base + 1j*freq*tau))
    return err.max(axis=1), tau[:,0,0], ratio*tau[:,0,0] if ratio else tau[:,1,0]


def search(rows, geom, ratio):
    """Deterministic numerical upper witness. Does not certify a global optimum."""
    w,a = normalized(rows)
    grid = np.array([0.]) if geom == "constant" else np.geomspace(1e-4, 1e4, 181)
    val,tx,ty = fixed_times(w,a,geom,grid,ratio)
    j = np.argmin(val)
    if 0 < j < len(grid)-1:
        def score(t):
            return fixed_times(w,a,geom,[t],ratio)[0][0]
        sol = minimize_scalar(score, bounds=(grid[j-1],grid[j+1]), method="bounded",
                              options={"xatol":1e-8})
        if sol.fun < val[j]:
            grid = np.array([sol.x])
            val,tx,ty = fixed_times(w,a,geom,grid,ratio)
            j = 0
    if tx[j] <= 0 or ty[j] < tx[j]:
        raise ArithmeticError("invalid ordered candidate")
    return grid[j], tx[j], ty[j]


def witness(rows, geom, params):
    T,tx,ty = params
    w,a = normalized(rows)
    den = kernel(T*w,geom)+1j*np.outer([tx,ty],w)
    d = abs(den)
    err = costs(a,d)
    g = ((a+err[:,None])*d).min(axis=1)
    check = np.max(abs(g[:,None]/d-a),axis=1)
    if not np.allclose(check, err, rtol=0, atol=1e-11):
        raise ArithmeticError("gain elimination failed")
    angular = 2*pi*np.array([.2,.4])
    lag = np.angle(kernel(T*angular,geom)+1j*np.outer([tx,ty],angular),deg=True)
    delta = lag[1]-lag[0]
    return dict(T_s=T, tau_X_s=tx, tau_Y_s=ty, ratio=ty/tx,
                gain_X=g[0], gain_Y=g[1], error_pct=100*err.max(),
                error_X_pct=100*err[0], error_Y_pct=100*err[1],
                lag_X_0p4_deg=lag[0,1], lag_Y_0p4_deg=lag[1,1],
                delta_0p2_deg=delta[0], delta_0p4_deg=delta[1])


# Independent, rational exclusion for a continuum of T and large r at 5%.
# The floating routines below only propose a conflicting pair and split time.
SCALE = 10**44
EPS = Q(1,10**7)


def exact_center(x, geom):
    """Rational approximation to B(i x) within 1e-7 for 0 <= x <= 655360."""
    if not 0 <= x <= 655360 or geom not in MODELS:
        raise ValueError("outside certificate")
    if x <= 400:
        # Truncate C=cosh, S=sinh(z)/z, V=3(C-S)/u. Powers cycle through i^n.
        sums = [[0]*4 for _ in range(3)]
        v = SCALE
        for n in range(61):
            if n:
                v = v*x.numerator//(x.denominator*2*n*(2*n-1))
            sums[0][n%4] += v
            sums[1][n%4] += v//(2*n+1)
            sums[2][n%4] += 3*v//((2*n+1)*(2*n+3))
        C,S,V = [(Q(a-c,SCALE),Q(b-d,SCALE)) for a,b,c,d in sums]
        (a,b),(c,d) = (C,S) if geom=="slab" else (S,V)
        if c*c+d*d < Q(1,4) or abs(a)+abs(b)>10**10:
            raise ArithmeticError("ill-conditioned division")
    else:
        z = Q(isqrt(int(x*SCALE*SCALE/2)),SCALE)
        (a,b),(c,d) = ((z,z),(Q(1),Q(0))) if geom=="slab" else ((Q(0),x),(3*(z-1),3*z))
    h = c*c+d*d
    return (a*c+b*d)/h,(b*c-a*d)/h


def positive(poly,cut,upper):
    """Prove strict positivity on [cut,infinity) or [0,cut], with rational tests."""
    a,b,c = poly
    at = (a*cut+b)*cut+c
    slope = 2*a*cut+b
    if at <= 0:
        return False
    if upper:
        return a > 0 and (slope >= 0 or 4*a*c > b*b)
    return c > 0 and (a <= 0 or b >= 0 or slope <= 0 or 4*a*c > b*b)


def proposals(freq, y, base, q, e):
    """Quadratic inequalities in 2 pi tau. Propose conflicts for exact replay."""
    l = (np.maximum(0,y-e)/q)**2
    h = (q*float((1+EPS)/(1-EPS))*(y+e))**2
    def coeff(v):
        return l[:,:,None]*v[:,None] - h[:,None,:]*v[None,:]
    A,B,C = coeff(freq**2),coeff(2*base.imag*freq),coeff(abs(base)**2)
    disc = B*B-4*A*C
    sqrt = np.sqrt(np.maximum(0,disc))
    impossible = np.argwhere((A>0)&(C>0)&((B>=0)|(disc<0)))
    if len(impossible):
        arm,i,j = impossible[0]
        return [(int(arm),int(i),int(j),Q(0),True)]
    with np.errstate(invalid="ignore",divide="ignore"):
        lo = np.where((A<0)&(C>0),(-B-sqrt)/(2*A),0)
        hi = np.where((A>0)&(disc>=0),(-B+sqrt)/(2*A),np.inf)
    return lo,hi


def excluded(rows, geom, ratio, lower, upper, e, reverse, tangent):
    """Cover a beta=2 pi T box by amplitude conflict or a verified phase bound."""
    center = (lower+upper)/2 if lower else Q(0)
    q = max(center/lower, upper/center) if lower else None
    f, x, y = zip(*rows)
    a = [[value/max(arm) for value in arm] for arm in (x,y)]
    size = 3 if geom=="slab" else 15
    qs = [1+v*(upper-center)/size for v in f]
    if q is not None:
        qs = [min(q,v) for v in qs]
    freq = np.array(f,float)
    base = kernel(float(center)*freq,geom)
    trial = proposals(freq,np.array(a,float),base,np.array(qs,float),float(e))
    if isinstance(trial,tuple):
        lo,hi = trial
        trial = []
        cross = (1,0,1/ratio) if reverse else (0,1,ratio)
        for p,s,r in ((0,0,1),(1,1,1),cross):
            i,j = np.unravel_index(lo[p].argmax(),lo[p].shape)
            k,l = np.unravel_index(hi[s].argmin(),hi[s].shape)
            u,v = lo[p,i,j],hi[s,k,l]/float(r)
            if u > v >= 0:
                cut = Q(format((u+v)/2,".12g"))
                trial = [(p,i,j,cut,False),(s,k,l,r*cut,True)]
                break
    if not trial:
        if tangent is None:
            return False
        i,j = np.unravel_index(lo[1].argmax(),lo[1].shape)
        k,l = np.unravel_index(hi[1].argmin(),hi[1].shape)
        if lo[1,i,j] <= 0 or not np.isfinite(hi[1,k,l]):
            return False
        left = Q(format(lo[1,i,j]*.99999,".12g"))
        right = Q(format(hi[1,k,l]*1.00001,".12g"))
        freq0 = Q(2,5)
        if not phase_test(geom,center,qs[f.index(freq0)],freq0,left,right,ratio,tangent,reverse):
            return False
        trial = [(1,i,j,left,False),(1,k,l,right,True)]
    cache = {}
    def factors(i):
        if i not in cache:
            b,c = exact_center(f[i]*center,geom)
            cache[i] = (f[i]**2, 2*f[i]*c, b*b+c*c)
        return cache[i]
    for arm,i,j,cut,above in trial:
        l2 = max(0,a[arm][i]-e)**2
        stretch = qs[i]*qs[j]*(1+EPS)/(1-EPS)
        h2 = (stretch*(a[arm][j]+e))**2
        poly = [l2*u-h2*v for u,v in zip(factors(i),factors(j))]
        if not positive(poly,cut,above):
            return False
    return True


def phase_test(geom, center, q, freq, left, right, r, target, low_group):
    """For t_Y in [left,right], bound tan(lag_Y - lag_X) at ratio extremum."""
    u,v = exact_center(center*freq,geom)
    delta = (q-1)*(abs(u)+abs(v)) + q*EPS
    sign = 1 if low_group else -1
    lo_u,lo_v = max(0,u-delta),max(0,v-delta)
    a,b,c = (lo_u,lo_v,u+delta) if low_group else (u+delta,v+delta,lo_u)
    # For the low group prove target*denominator - numerator > 0.
    A = sign*target/r
    B = sign*(target*b*(1+1/r)-(1-1/r)*c)
    C = sign*target*(a*a+b*b)
    x = left*freq
    return positive((A,B+2*A*x,C+B*x+A*x*x),freq*(right-left),False)


def prove(data, geom, bound, e=Q(1,20), reverse=False, tangent=None):
    """Exclude the ratio family, or bound its phase tangent on all feasible boxes."""
    if not isinstance(e,Q) or not 0 < e < Q(1,10):
        raise ValueError("expected exact tolerance")
    bound = Q(bound)
    rows = [tuple(Q(str(v)) for v in row) for row in data]
    if (bound <= 0 or any(min(row)<=0 for row in rows)
            or any(p[0]>=s[0] for p,s in zip(rows,rows[1:]))):
        raise ValueError("positive ordered inputs required")
    if tangent is not None and (not isinstance(tangent,Q) or tangent<=0):
        raise ValueError("expected rational phase threshold")
    if rows[0][0] != Q(1,100) or rows[-1][0] > 10:
        raise ValueError("expected S19 low endpoint and f <= 10 Hz")
    # High tail. Relative kernel error <5%. Enhanced ratio second/first
    # <= (1.05/.95)/sqrt(2) for all nonnegative series resistances.
    peak = max(row[1] for row in rows)
    if rows[1][0] != 2*rows[0][0] or 2*max(0,rows[1][1]-peak*e)**2 <= (
            Q(105,95)*(rows[0][1]+peak*e))**2:
        raise ValueError("tail check failed")
    stack = [(Q(0), Q(1,2**14))]+[(Q(2)**k,Q(2)**(k+1)) for k in range(-14,16)]
    count = 0
    while stack:
        a,b = stack.pop()
        if excluded(rows,geom,bound,a,b,e,reverse,tangent):
            count += 1
        else:
            if a == 0 or b-a < Q(1,10**10):
                raise ArithmeticError(("inconclusive", a,b))
            m = (a+b)/2
            stack.extend([(a,m),(m,b)])
    return count


def certify_witness(rows, model, beta, t, r, gx, gy, e, tail=False):
    """Check rational angular times, gains and ratio with exact kernel enclosures."""
    if not all(isinstance(v,Q) and v > 0 for v in (beta,t,r,gx,gy,e)):
        raise ValueError("need positive rational parameters")
    f,x,y = zip(*[tuple(Q(str(v)) for v in row) for row in rows])
    for i,freq in enumerate(f):
        u,v = exact_center(beta*freq,model)
        arms = [(x,t,gx),(y,t*r,gy)]
        if tail:
            # Holding t_Y and the gains fixed, X amplitudes increase as t_X -> 0.
            arms.append((x,Q(0),gx))
        for arm,time,gain in arms:
            a = arm[i]/max(arm)
            d2 = u*u+(v+time*freq)**2
            if (max(0,a-e)**2*d2 > (gain*(1-EPS))**2 or
                    (a+e)**2*d2 < (gain*(1+EPS))**2):
                raise ArithmeticError("uncertified fit")


def results(data):
    fits, certified, bounds, stress = [],[],[],[]
    for model in ("constant",)+MODELS:
        extra = {"constant":(), "slab":(2.52,18.5), "sphere":(2.52,10.6)}[model]
        for r in RATIOS+extra+(None,):
            params = search(data,model,r)
            row = witness(data,model,params)
            fits.append(dict(model=model,search="fixed" if r else "free",**row))
            if model != "constant" and r in extra+(5.,20.,1000.):
                # Choose rational beta=2 pi T, t=2 pi tau_X rather than
                # introducing any transcendental constants into the check.
                beta,t = (Q(format(2*pi*p,".8g")) for p in params[:2])
                gx,gy = (Q(format(row["gain_"+key],".8g")) for key in "XY")
                eps = Q(int(1000*row["error_pct"])+1,100000)
                certify_witness(data,model,beta,t,Q(str(r)),gx,gy,eps)
                tail = model=="slab" and r==1000.
                if tail:
                    certify_witness(data,model,beta,t,Q(str(r)),gx,gy,Q(".073"),tail=True)
                certified.append(dict(model=model,ratio=r,beta=str(beta),t_X=str(t),
                                      g_X=str(gx),g_Y=str(gy),upper_pct=float(100*eps),
                                      all_larger_ratios_upper_pct=7.3 if tail else ""))
        if model == "constant":
            continue
        cap, threshold = ("18.7",".05138") if model=="slab" else ("10.8",".07177")
        checks = [("2.5",".05",True,None),(cap,".05",False,None),
                                ("20",threshold,False,None),("5",".075",True,".375"),
                                ("20",".075",False,".45")]
        if model == "sphere":
            checks.append(("23",".075",False,None))
        for limit,e,low,tan in checks:
            count = prove(data,model,Q(limit),Q(e),low,Q(tan) if tan else None)
            bounds.append(dict(model=model,peak_pct=float(100*Q(e)),
                               ratio_test="at_most" if low else "at_least",r=limit,
                               result="impossible" if not tan else ("tan_lt" if low else "tan_gt"),
                               tan_delta_at_0p4=tan or "",finite_boxes=count))
        for cut in ("delete_pair","through_1Hz","through_0p5Hz"):
            if cut == "delete_pair":
                parts = [data[:i]+data[i+1:] for i in range(len(data))]
            else:
                fmax = 1. if cut=="through_1Hz" else .5
                parts = [[p for p in data if p[0]<=fmax]]
            errors = [witness(d,model,search(d,model,20.))["error_pct"] for d in parts]
            proof = ""
            if len(parts)==1 and errors[0] > 5:
                proof = prove(parts[0],model,20)
            stress.append(dict(model=model,subset=cut,r=20,n=len(parts[0]),trials=len(parts),
                               min_error_pct=min(errors), max_error_pct=max(errors),
                               found_at_5pct=sum(e<=5 for e in errors),
                               found_at_7p5pct=sum(e<=7.5 for e in errors),
                               exclude_ge20_at_5pct_boxes=proof,
                               deleted_Hz_passing_5pct=" ".join(format(p[0],".8g") for p,u in
                                 zip(data,errors) if u<=5) if cut=="delete_pair" else ""))
    return dict(fits=fits, witnesses=certified, certificates=bounds, sensitivity=stress)


def run(path,write=False):
    for name,rows in results(source(path)).items():
        buf = StringIO()
        writer = csv.DictWriter(buf,fieldnames=list(rows[0]),lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: format(v,".7g") if isinstance(v,float) else v for k,v in row.items()})
        target = RESULTS/("contact_diffusion_"+name+".csv")
        if write:
            target.write_text(buf.getvalue())
        elif target.read_text() != buf.getvalue():
            raise ValueError("stale "+target.name)
        print(target.name, len(rows), "rows")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workbook", type=Path, required=True)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    run(args.workbook,args.write)
