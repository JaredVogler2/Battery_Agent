"""Optional F06 numerical search. Exact validation is in certificate.py."""
import mpmath as mp
import json
from pathlib import Path

# Initial guesses estimated by discretizing the signed measure and observation time.
# Each row gives error, interior times, rates, signed mode amplitudes and contrast.
SEEDS = [
    ('.2', [.04], [3.3], [.34], [-1,1]),
    ('.1', [.2], [2.], [.75], [-1.87,1.87]),
    ('.05', [.41], [1.5], [1.23], [-3.13,3.13]),
    ('.04', [.446], [1.3], [1.37], [.36,-4.4,4.04]),
    ('.025', [.01,.52], [1.02,11.4], [1.67,-.07], [1.15,-7.56,6.41]),
    ('.01', [.167,.65], [.804,5.72], [2.167,-.239], [-.033,3.66,-17.51,13.88]),
    ('.005', [.018,.252,.707], [.664,4.08,19.9], [2.58,-.31,.034], [-1.53,11.2,-36,26.3]),
    ('.001', [.036,.167,.437,.803], [.49,2.73,7.84,26.], [3.48,-.496,.14,-.027], [3.28,-20.84,74.95,-167.3,109.92]),
]


def solve(error, times, rates, weights, coeff):
    mp.mp.dps = 66
    n = len(rates)
    offset = len(coeff) == n+2
    def unpack(x):
        t = ([0] if offset else [])+list(x[:n])+[1]
        return t,x[n:2*n],x[2*n:3*n],x[3*n:]
    def f(*x):
        t,k,w,c = unpack(x)
        def total(v, a):
            return sum(m*mp.exp(-p*a) for m,p in zip(v,k))
        val = [a+total(w,a) for a in t]
        vals = [val[i+1]-val[i]-(-1)**(len(t)-i)*4*mp.mpf(error) for i in range(len(t)-1)]
        deriv = [1-total([u*v for u,v in zip(w,k)],a) for a in x[:n]]
        dual = [sum(c)]
        for j,r in enumerate(k):
            dual += [sum(b*mp.exp(-r*a) for b,a in zip(c,t))+(-1)**j,
                     sum(a*b*mp.exp(-r*a) for b,a in zip(c,t))]
        return vals+deriv+dual
    sol = mp.findroot(f, times+rates+weights+coeff, tol=mp.mpf('1e-51'), maxsteps=60)
    out = unpack(list(sol))
    return [[mp.nstr(x, 39) for x in u] for u in out]


if __name__=='__main__':
    data = {}
    for row in SEEDS:
        data[row[0]] = solve(*row)
        print(row[0], data[row[0]], flush=True)
    (Path(__file__).parent/'witnesses.json').write_text(json.dumps(data,indent=2)+'\n')
