"""Independent continuous check of the positive blend bound, requires SciPy.

Use linear inequalities tangent to the perspective of each primitive. The
outer approximation can only increase the best energy. No voltage price is
taken from the proposed certificate. The 3 V test is split at the reference
discharge and uses monotone shared bus voltage for the upper portion.
"""
from itertools import product
from scipy.optimize import linprog
from pair import raw, AREA, MASS, K, FOILS, FORMULATION
from materials import exact_pair, level
from limits import truncate
from blend import ERRORS, envelope


def outer(e, phi, stack, shifted=False, boundary=None, high=False):
    curves,inputs = raw()
    names = ("Al","Mo","O2")
    n = curves["pre"]
    # Normalize from mWh/cm² and mg/cm² to unit final mass.
    # Variables T, total I, total Q, N, (mass in mg, q, p energy) per positive.
    T,I,Q,N = range(4)
    def row():
        return [0.]*13
    ub = []
    eq = []
    dry = row()
    dry[T] = MASS["pre"] + 4000/K
    if stack:
        dry[T] = (dry[T]+3.28)*AREA+FOILS
    dry_weight = .90 if stack else 1.
    cost = row()
    cost[N] = 1000
    balance = row()
    balance[Q] = -1.
    low, upper = row(), row()
    low[I],upper[I] = -1.,1.
    for a,b,j,k in [(e.input_low,1,T,I),(1,e.input_high,I,T),(1,1,Q,I)]:
        r = row()
        r[j],r[k] = a,-b
        ub.append(r)
    if boundary is not None:
        r = row()
        sign = -1 if high else 1
        r[Q],r[T] = sign,-sign*boundary
        ub.append(r)
        bus = 3+n.sample(boundary)[0]
    for i,name in enumerate(names):
        p = curves[name]
        m,x,y = range(4+i*3,7+i*3)
        balance[x] = 1.
        dry[m] = 1/phi
        cost[y] = -1000
        low[m] = (inputs[name]-e.pos_input)/1000
        upper[m] = -(inputs[name]+e.pos_input)/1000
        dv = e.pos_V+level(name,shifted)
        cap = p.total+e.pos_axis
        if high:
            # Enforce the per-component terminal threshold by direct interpolation.
            j = next(j for j,v in enumerate(p.y) if v+dv < bus-1e-12)
            cap = p.x[j-1]+(p.x[j]-p.x[j-1])*(p.y[j-1]+dv-bus)/(p.y[j-1]-p.y[j])
        r = row()
        r[x],r[m] = 1.,-cap/1000
        ub.append(r)
        for a in [*p.x,inputs[name]]:
            v,energy = p.sample(a)
            interp = energy-a*v+e.pos_axis*(p.y[0]-v)
            r = row()
            r[m],r[x],r[y] = -interp/1000,-v-dv,1.
            ub.append(r)
    for a in [*n.x,max(0.,e.input_high-e.neg_axis)]:
        v,energy = n.sample(a)
        r = row()
        r[N],r[Q],r[T] = -1.,v-e.neg_V,energy-a*v+e.neg_axis*(n.y[0]-v)
        ub.append(r)
    eq += [dry,balance]
    ub += [low,upper]
    bounds = [(0,None)]*13
    bounds[N] = (None,None)
    res = linprog(cost,ub,[0.]*len(ub),eq,[dry_weight,0.],bounds,
                  options={"dual_feasibility_tolerance":1e-9,
                           "primal_feasibility_tolerance":1e-9})
    if not res.success:
        raise RuntimeError(res.message)
    return -res.fun


if __name__ == "__main__":
    for c,shift in product((2.,3.), (True,False)):
        t,m = exact_pair("pre","Al",cutoff=c)
        r = t.run(m)
        z = truncate(t,m,r,r.charge_mAh)
        cuts = [(None,False)] if c==2 else [(z.return_mAh,False),(z.return_mAh,True)]
        score = max(outer(ERRORS["printed"], 1/FORMULATION["Al"], True,
                          shift, q, upper) for q,upper in cuts)
        print("nominal", c, shift, "primal", z.Wh_kg, "outer", score)
        if abs(score-z.Wh_kg)>1e-5:
            raise ValueError("Relaxation did not verify reference")
    for name, e in ERRORS.items():
        for stack in (False,True):
            extra = (AREA,3.28,FOILS,.10) if stack else ()
            high = envelope(e,.5,*extra)[0][0]
            score = outer(e,.5,stack)
            print(name,"stack" if stack else "bare","outer",score,"price bound",high)
            if score > high+1e-5 or high-score > .25:
                raise ValueError("Cross-check outside tolerance")
