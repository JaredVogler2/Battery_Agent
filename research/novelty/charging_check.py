"""Independent, light numerical challenges to charging claims. Run with Python 3.10+.

No project code, fitted rates, amplitudes or reported tolerances are read.
Only C10 uses exact rationals. The other checks cannot certify global optimality.
"""
from collections import Counter
from csv import DictReader
from fractions import Fraction
from itertools import combinations
from math import cos, exp, fsum, pi, sin, sqrt
from pathlib import Path


def rows(name):
    path = Path(__file__).resolve().parents[2]/'projects/charging/results'/f'{name}.csv'
    return DictReader(path.read_text().splitlines())


def archives():
    # Row aggregates only, no raw source replay.
    paired = [r for r in rows('particle_comparisons')
              if r['method']=='median' and r['status']=='paired']
    assert len(paired)==78
    for r in paired:
        assert abs(float(r['adjusted_mV'])) < abs(float(r['original_mV']))
    print("C08 mean absolute mV", *(round(fsum(abs(float(r[k])) for r in paired)/len(paired),5)
                                  for k in ('original_mV','adjusted_mV')))
    per = {}
    for temp in ('10','20'):
        per[temp] = {(r['model'],r['cell'],r['soc']):float(r['stress_mV'])>5
                     for r in rows('pulse_history_primary') if r['pair']=='1-3' and
                     r['model'] in ('HAKADI','CY') and r['T']==temp and
                     r['status']=='ok' and float(r['max_step'])<=61}
    same = per['10'].keys() & per['20'].keys()
    counts = [sum(p[k] for k in same) for p in per.values()]
    assert (len(same),counts)==(18,[16,0])
    print("C92 common settings, exclusions at 10 and 20 C",len(same),counts)
    print("C92 common settings by serial",sorted(Counter(k[:2] for k in same).items()))
    print("C92 exclusions at 10 C",sorted(Counter(k[:2] for k in same if per['10'][k]).items()))


def voltage():
    # C10. Solve moment equalities by elimination, fixing last signed mass at one.
    x = [Fraction(n, 10**12) for n in (88089951054, 318743143763, 604068364951,
                                        838129020380, 963550664180)]
    mat = [[t**k - t for t in x] for k in range(2, 6)]
    for i in range(4):
        mat[i] = [a / mat[i][i] for a in mat[i]]
        for j in range(4):
            if j != i:
                mat[j] = [a - mat[j][i]*b for a, b in zip(mat[j], mat[i])]
    w = [-row[-1] for row in mat] + [Fraction(1)]
    scale = max(sum(max(t, 0) for t in w), sum(max(-t, 0) for t in w))
    def gap(k):
        return 200 * sum(a*(t**k-t) for a, t in zip(w, x)) / scale
    assert all(gap(i) == 0 for i in range(1, 6))
    assert Fraction("20.1196745490") < abs(gap(30))/2 < Fraction("20.1196745492")
    print(f"C10 fixed-node lower bound, mV   {float(abs(gap(30))/2):.12f}")


def sphere():
    # C25. Integrate the unit-flux series at t=1 using tan(x)=x.
    def root(i):
        a, b = i*pi, (i+.5)*pi
        for _ in range(55):
            x = (a+b)/2
            if (sin(x)-x*cos(x))*(-1)**i < 0:
                a = x
            else:
                b = x
        return (a+b)/2
    lam = [root(i)**2 for i in range(1, 21)]
    for theta in (.1, .1005):
        s = 3*theta + .2 - 2*fsum(exp(-x*theta)/x for x in lam)
        b = uptake(theta)/(3*theta)
        m = 1/(s*b)
        assert (m < .8) == (theta == .1)
        print(f"C25 theta={theta:g}, peak ratio        {m:.10f}")


def uptake(t):
    if t == 0:
        return 0.
    z = pi*pi*t
    return 1 - 6/pi**2 * fsum(exp(-n*n*z)/n**2 for n in range(1, int(sqrt(45/z))+2))


def horizon():
    # C45. Given ONLY the proposed times, refit all nuisance parameters.
    for row in rows('uptake_horizon'):
        if row['target'] != '.02':
            continue
        free = row['free_offset'] == '1'
        ts = ([0] if free else []) + [float(row[k]) for k in ('time_1','time_2','horizon')]
        ms = [(uptake(t/.25)+uptake(t/2.25))/2 for t in ts]
        def risk(rate):
            fs = [uptake(rate*t) for t in ts]
            # For a free offset the residual range is piecewise linear in gain.
            # With a fixed baseline balance a positive and a negative residual.
            def at_gain(g):
                rs = [a-g*b for a, b in zip(ms, fs)]
                return (max(rs)-min(rs))/4 if free else max(map(abs,rs))/2
            sign = -1 if free else 1
            return min(at_gain((ms[i]+sign*ms[j])/(fs[i]+sign*fs[j]))
                       for i,j in combinations(range(len(ts)), 2))
        # Coarse profile followed by local scalar refinement.
        rates = [2**(i/16) for i in range(-64,65)]
        i = min(range(len(rates)), key=lambda j:risk(rates[j]))
        assert 0 < i < len(rates)-1
        lo, hi = rates[i-1], rates[i+1]
        for _ in range(80):
            a, b = (2*lo+hi)/3, (lo+2*hi)/3
            if risk(a) < risk(b):
                hi = b
            else:
                lo = a
        tol = risk((lo+hi)/2)
        assert (tol < .02) == (row['kind'] == 'below') and abs(tol-.02) < 2e-9
        print(f"C45 offset={int(free)}, T={ts[-1]:.8f}    {tol:.13f}")


def rest():
    # C96 and C101. Re-locate all stationary rates independently by sign changes.
    for coefficients, expected in (
        ([(.6518098466112296,2.4052071003420100),(1.6644800189395403,-.3937104574437436)],
         5.96959471785),
        ([(.705200204592714,3.137611822387673),(1.836040784154853,-1.196618447142709),
          (2.3,.405729998431707)],5.61176421805)):
        weights = [(4,1+sum(c for _,c in coefficients))]+[(4-s,-c) for s,c in coefficients]
        def residual(rate, derivative):
            return fsum(c*(-t if derivative else 1)*exp(-rate*t)
                        for t,c in weights+[(5,-1)])
        peaks = []
        for i in range(400):
            a,b = i/50,(i+1)/50
            if residual(a,1)*residual(b,1) >= 0:
                continue
            for _ in range(45):
                mid = (a+b)/2
                if residual(a,1)*residual(mid,1) <= 0:
                    b = mid
                else:
                    a = mid
            peaks.append(abs(residual(a,0)))
        assert len(peaks)==len(weights)
        risk = .5*sum(abs(c) for _,c in weights)+1000*max(peaks)
        assert abs(risk-expected)<1e-10
        print(f"C96/101 {len(weights)}-term rule, mV       {risk:.10f}")


if __name__ == '__main__':
    archives()
    voltage()
    sphere()
    horizon()
    rest()
