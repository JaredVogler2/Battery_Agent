"""Independent linear-program checks. Optional NumPy and SciPy."""
from math import exp, log

import numpy as np
from scipy.optimize import linprog
from common import records
from rates import markers, identified
from sequence import path


def rate_check():
    count, worst = 0, 0.
    for err in (2., 3., 5., 7.):
        for cell in ("Si","treated"):
            rows = list(markers(cell, err))
            keys = sorted({s for s,a,b in rows})
            eye = np.eye(len(rows)+len(keys))
            # One latent slow response per point plus 4 losses.
            for kind, f in (("absolute",float), ("ratio",log)):
                lhs, rhs = [], []
                for i,(k,lo,hi) in enumerate(rows):
                    y = eye[4+i]-eye[keys.index(k)]
                    lhs.extend([y, -y])
                    rhs.extend([f(hi),-f(lo)])
                    if i:
                        lhs.append(eye[4+i]-eye[4+i-1])
                        rhs.append(0)
                for i in range(1,4):
                    lhs.append(eye[i-1]-eye[i])
                    rhs.append(0)
                exact = identified(rows, kind)
                for i,k in enumerate(keys[1:], 1):
                    for sign in (-1,1):
                        lp = linprog(sign*eye[i], A_ub=lhs, b_ub=rhs,
                                     bounds=[(0,0)]+[(None,None)]*(len(eye)-1))
                        if not lp.success:
                            raise ValueError(lp.message)
                        y = lp.x[i]
                        if kind == "absolute":
                            error = y-exact[k][int(sign<0)]
                        else:
                            error = exp(-y)-exact[k][int(sign>0)]
                        worst = max(worst, abs(error))
                        count += 1
    return count, worst


def activation_check():
    # Each arm has scale z, origin offset v in capacity units, six
    # positive terminal magnitudes. Final variable is the stock limit.
    eye = np.eye(17)
    lhs,rhs = [], []
    for off in (0,8):
        z,v = eye[off:off+2]
        lhs.extend([-z,z,v-z,-v-z])
        rhs.extend([-250/457,250/453,0,0])
    for r in records("activation_readings"):
        off = 0 if r["anode"]=="Si" else 8
        z,v = eye[off:off+2]
        i = off+2*int(r["cycle"])
        c,d = eye[i:i+2]
        e = float(r["CE_percent"])/100
        lhs.extend([d-(e+.00005)*c, (e-.00005)*c-d])
        rhs.extend([0,0])
        for vec,name in [(c,"x_charge"),(d,"x_discharge")]:
            x = float(r[name])-float(r["x0"])
            lhs.extend([vec+v-(x+3)*z, -vec-v+(x-3)*z])
            rhs.extend([0,0])
    steps = np.array([(eye[2+i]-eye[10+i])*(-1)**i for i in range(6)])
    sums = steps.cumsum(axis=0)
    count, worst = 0, 0.
    for sign in (-1,1):
        for t, step, d in path("CE", sign):
            for vec,value in ((steps[t-1],step), (sums[t-1],d)):
                lp = linprog(-sign*vec,A_ub=lhs,b_ub=rhs,bounds=(None,None))
                if not lp.success:
                    raise ValueError(lp.message)
                worst = max(worst, abs(value+sign*lp.fun))
                count += 1
    # Minimum stock for exact common background, requiring nonnegative
    # cumulative difference throughout, including after charge three.
    for vec in sums:
        lhs.extend([-vec,vec-eye[-1]])
        rhs.extend([0,0])
    lp = linprog(eye[-1], A_ub=lhs, b_ub=rhs, bounds=(None,None))
    if not lp.success:
        raise ValueError(lp.message)
    return count, worst, lp.fun*.0102


if __name__ == "__main__":
    n, diff, stock = activation_check()
    k, err = rate_check()
    print(f"{n} activation extrema, max error {diff:.4g}, minimum stock {stock:.9f} mAh/cm²")
    print(f"{k} rate extrema, max error {err:.4g}")
    if max(diff,err) > 1e-7:
        raise ValueError("LP mismatch")
