"""C73–76. Passive contact ambiguity and certificates for relaxation strength.

Use s=i f, f in hertz, normalize the blocking coefficient to unity. Every
exclusion below is checked with rational arithmetic. Angles and example
amplitudes are rounded for display. No fitting solver is required.
"""
import argparse
from fractions import Fraction as Q
from math import atan2, comb, degrees, lcm, sqrt
from pathlib import Path

from contact_phase import contact, intervals
from optical_relaxation import OUT,table,verify

# peak error, cap to exclude, high-frequency indices, multipliers,
# enhanced R, two gains and a common list of (rate, strength).
TRIALS = [
 ('.03','9.4',[9,11],['.074','.024','2.29'],
  ['2.25342076','1.01454010','1.18719649'],
  [('1.53167387','13.98040273'),('.2656025','.75302108')]),
 ('.05','6.2169745',[9,11],['.07367971050745','.02378362836856','2.291319689643'],
  ['2.783720254132','0.985767625355','1.256906363871'],
  [('.628830119021','6.216974677665')]),
 ('.075','3.7719943',[9],['.125581890368','1.518555837105'],
  ['3.537309624859','0.950861903208','1.363935994447'],
  [('.526003117721','3.771994411352')]),
 ('.10','1.7807820',[6,9],['.176927391151','.118348554016','1.48831916588'],
  ['4.425110505362','0.919365371464','1.50491492954'],
  [('.376344946008','1.780782135951')]),
]


def impedance(f,R,modes):
    """Real and imaginary parts of s Z_total = 1 + R s + sum w s/(s+t)."""
    return (1+sum(w*f*f/(t*t+f*f) for t,w in modes),
            R*f+sum(w*t*f/(t*t+f*f) for t,w in modes))


def check_fit(rows,e,X,Y,gx,gy,modes):
    if min(X,Y,gx,gy)<=0 or any(t<=0 or w<=0 for t,w in modes):
        raise ValueError('passivity or gain')
    phase,peak = {},0
    for f,lx,ly in intervals(rows,e):
        angles = []
        for R,g,(l,h) in [(X,gx,lx),(Y,gy,ly)]:
            a,b = impedance(f,R,modes)
            norm = a*a+b*b
            if not l*l*norm<=g*g<=h*h*norm:
                raise ValueError(('outside bands',float(f),float(R),float(g/sqrt(norm))))
            angles.append(degrees(atan2(b,a)))
            peak = max(peak,abs(float(g/sqrt(norm)-(h-e))))
        phase[f] = angles
    return peak,phase


def coefficients(rows,e,indices,weights):
    """Necessary contrasts sum c_i |sZ_i|^2 >= 0. X and Y both use index 1."""
    data = intervals(rows,e)
    if min(weights)<=0 or len(weights)!=len(indices)+1:
        raise ValueError('need positive weights for each contrast')
    x0 = data[1][1][0]
    y0 = data[1][2][0]
    if min(x0,y0)<=0:
        raise ValueError('empty reference')
    out = [(data[0][0],False,weights[-1]*(data[0][2][1]/y0)**2),
           (data[1][0],False,-weights[-1])]
    for i,w in zip(indices,weights[:-1],strict=True):
        out.extend([(data[i][0],True,w),(data[1][0],True,-w*(x0/data[i][1][1])**2)])
    return out


def multiply(a,b):
    res = [Q(0)]*(len(a)+len(b)-1)
    for i,u in enumerate(a):
        for j,v in enumerate(b):
            res[i+j] += u*v
    return res


def kernel(terms,cap,ratio,inverse):
    """Integer coefficient matrix, after clearing all positive denominators."""
    if cap<=0 or ratio<=1 or inverse not in (Q(0),1/ratio):
        raise ValueError('unexpected bound')
    if sum(c*f*f for f,X,c in terms if X)<=0:
        raise ValueError('need convexity in enhanced resistance')
    den = sorted(set(f for f,X,c in terms))
    size = 2*len(den)+1
    m = [[Q(0)]*size for i in range(size)]
    b = [Q(0)]*size
    a = Q(0)
    for f,X,c in terms:
        z = f*inverse if X else f
        a += c*z*z
        d = [Q(1)]
        for g in den:
            if g!=f:
                d = multiply(d,[g*g,0,1])
        re = multiply(d,[(1+cap)*f*f,0,1])
        im = multiply(d,[0,cap*f,0])
        for i in range(size):
            b[i] += c*z*im[i]
            for j in range(size):
                m[i][j] += c*(re[i]*re[j]+im[i]*im[j])
    if a>=0:
        raise ValueError('need concave quadratic in weak resistance')
    k = [[v-b[i]*b[j]/a for j,v in enumerate(row)] for i,row in enumerate(m)]
    scale = lcm(*(v.denominator for row in k for v in row))
    return [[int(v*scale) for v in row] for row in k]


def split(p):
    """Projective subdivision at 1. For degree n use t=z/(2+z) and t=1+2z."""
    n=len(p)-1
    left = [2**(n-j)*sum(p[i]*comb(n-i,j-i) for i in range(j+1)) for j in range(n+1)]
    right = [2**j*sum(p[i]*comb(i,j) for i in range(j,n+1)) for j in range(n+1)]
    return left,right


def negative(mat,max_depth=32):
    """Prove negativity on [0,infinity]^2, including both limits at infinity."""
    def visit(M,d):
        if all(v<0 for row in M for v in row):
            return 1,d
        if d==max_depth or any(M[i][j]>=0 for i in (0,-1) for j in (0,-1)):
            raise ArithmeticError('unresolved or nonnegative polynomial')
        count = deepest = 0
        for x in zip(*(split(row) for row in M)):
            for y in zip(*(split(col) for col in zip(*x))):
                n,k = visit(y,d+1)
                count += n
                deepest = max(deepest,k)
        return count,deepest
    return visit(mat,0)


def storage(rows):
    budgets,angles,proofs = [],[],[]
    for eps,cap,idx,c,g,modes in TRIALS:
        e = Q(eps)
        x,gx,gy = map(Q,g)
        m = [tuple(map(Q,wt)) for wt in modes]
        peak,phase = check_fit(rows,e,x,20*x,gx,gy,m)
        W = sum(w for t,w in m)
        if W<=Q(cap):
            raise ArithmeticError('bounds conflict')
        budgets.append(dict(allowance=eps,W_excluded=cap,W_feasible=f'{float(W):.12f}',
                      max_abs_error=f'{peak:.12f}',modes=len(m),resistance_X=g[0]))
        for f,(a,b) in phase.items():
            angles.append(dict(allowance=eps,Hz=str(float(f)),enhanced_deg=f'{a:.8f}',
                               weak_deg=f'{b:.8f}',delta_deg=f'{b-a:.8f}'))
        terms = coefficients(rows,e,idx,list(map(Q,c)))
        for u in (Q(0),Q(1,20)):
            n,depth = negative(kernel(terms,Q(cap),Q(20),u))
            proofs.append(dict(allowance=eps,inv_ratio=str(u),leaves=n,depth=depth,
                               enhanced_indices=' '.join(map(str,idx)),multipliers=' '.join(c)))
    return {OUT/'contact_storage_cost.csv':table(budgets),
            OUT/'contact_storage_lags.csv':table(angles),
            OUT/'contact_storage_proof.csv':table(proofs)}


def window(rows):
    # For known lower/upper rate limits and independent reactive impedance,
    # a necessary observed ratio after allowing independent channel errors.
    ans = []
    for eps,cap,*rest in TRIALS:
        for k in (Q(1),Q(2),Q(5),Q(10),Q(20)):
            W = Q(cap)
            floor = (1+W*k*k/(1+k*k))/(1+W/(1+k*k))
            for error in (Q(0),Q('.02'),Q('.05')):
                ans.append(dict(allowance=eps,extension=str(k),relative_error=str(float(error)),
                           true_ratio_floor=f'{float(floor):.9f}',
                           observed_ratio_floor=f'{float(floor*(1-error)/(1+error)):.9f}'))
    return {OUT/'contact_storage_window.csv':table(ans)}


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('workbook',type=Path)
    parser.add_argument('--write',action='store_true')
    args = parser.parse_args()
    data = contact(args.workbook)
    verify({**storage(data),**window(data)},args.write)
