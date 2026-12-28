"""F19 analytical equal-current circuit comparisons. Units V, A, Ah, Wh, g."""
from fractions import Fraction as F
from math import sqrt
from itertools import pairwise
from pathlib import Path
import csv
from io import StringIO

HERE = Path(__file__).resolve().parent
I = 11.7
RESERVE = .98
STATES = {120:(15,20,24,30), 240:(16,20,24,30)}
# Integer witnesses only. Found by solving a one-hot multiplicity MILP
# for contact conductances with linear equal-resistance constraints.
# Each digit is a relative conductance at one abstract edge. See methods.
WEIGHTS = {
    120: "421442442444444242244424444242444444244244124",
    240: "621432362161366234343334263342444141262363333333333363262141444243362333333463662161262234126",
}
LIGHT = {
    120: "411242241224244224442414241422222444142242114",
    240: "611261131361226262323331313132323333333231313132323132333433423141322231313262622163131162116",
}
DEVICE_G = .774  # PG-HSOF-8-1 manufacturer metadata
COPPER = .017241 * 8.96   # ohm mm²/m times g/(m mm²)


def eligibility(n, reserve, block=1):
    """Shortest covering chain among integer divisors of n. Exact values."""
    states = [x for x in range(1,36) if n%x==0 and x%block==0]
    starts = {}
    for s in states:
        if s*2 > 70-reserve or s*F(43,10) < 48+reserve:
            continue
        choices = [p+(s,) for a,p in starts.items() if (48+reserve)*s <= (70-reserve)*a]
        if s*F(43,10) <= 70-reserve:
            choices.append((s,))
        if choices:
            starts[s] = min(choices,key=lambda x:(len(x),x))
    eligible = [p for s,p in starts.items() if s*2 >= 48+reserve]
    return min(eligible,key=lambda x:(len(x),x),default=None)


def guard(z):
    return min([70-F(43,10)*z[0], 2*z[-1]-48] +
               [F(70*a-48*b,a+b) for a,b in pairwise(z)])


def searches():
    yield "reserve_V","balanced_block","max_states","min_cells","series","headroom_V"
    for g in (0,F(1,2),1,F(6,5),F(3,2),2):
        for block in (1,2):
            for allowed in (35,3):
                for n in range(1,1001):
                    z = eligibility(n,g,block)
                    if z and len(z) <= allowed:
                        yield float(g),block,allowed,n," ".join(map(str,z)),float(guard(z))
                        break
                else:
                    yield float(g),block,allowed,"",">1000",""


def thresholds(z):
    return [118/(a+b) for a,b in pairwise(z)]


def matrix(n):
    """Return each series partition as paths through switched edges."""
    z = STATES[n]
    seams = sorted({j for s in z for j in range(s,n,s)})
    ids = [(j,t) for j in seams for t in ("in","chain","out")]
    paths = {}
    for s in z:
        paths[s] = []
        for a in range(0,n,s):
            edge = [h for h,(j,t) in enumerate(ids) if
                    (j==a and t=="in") or (j==a+s and t=="out")
                    or (a<j<a+s and t=="chain")]
            paths[s].append(edge)
    return seams, paths


def balanced(n,weights_by_size=WEIGHTS):
    seams,paths = matrix(n)
    weights = [int(v) for v in weights_by_size[n]]
    if len(weights) != 3*len(seams):
        raise ValueError("Missing gates")
    costs = []
    for p in paths.values():
        # All paths must have identical weighted resistance, exactly.
        cost, = {sum(F(1,weights[h]) for h in v) for v in p}
        costs.append(float(cost))
    return costs,weights


def topology():
    yield ("N","series","parallel","banks","bilateral_devices","min_contacts",
           "max_contacts","conducting_banks","matched_units_per_path",
           "min_ideal_V","max_ideal_V","cell_current_A","bus_A")
    for n,z in STATES.items():
        costs,w = balanced(n)
        _,paths = matrix(n)
        lo = thresholds(z)+[2.]
        hi = [4.3]+thresholds(z)
        for j,s in enumerate(z):
            lengths = list(map(len,paths[s]))
            yield (n,s,n//s,len(w),2*sum(w),min(lengths),max(lengths),
                   sum(lengths),costs[j],lo[j]*s,hi[j]*s,I,n/s*I)


def handoffs():
    yield ("N","prior_s","next_s","per_cell_V","prior_V","next_V","step_V",
           "min_R_ohm","max_R_ohm","min_ramp_ms","max_break_us","direct_step_heat_J")
    c = .010
    for n,z in STATES.items():
        for (a,b),v in zip(pairwise(z),thresholds(z)):
            step = (b-a)*v
            prev, nxt = n/a*I, n/b*I
            yield (n,a,b,v,a*v,b*v,step,step/nxt,.24/nxt,
                   1e3*c*step/nxt,1e6*c*(a*v-.24-48)/prev,.5*c*step**2)


def fit(n, q, weights_by_size=WEIGHTS):
    """Ah per switched bank, and weighted Ah times resistance units."""
    seams,paths = matrix(n)
    _,w = balanced(n,weights_by_size)
    d = [0.]*len(w)
    for s,x in zip(STATES[n],q):
        for p in paths[s]:
            for k in p:
                d[k] += x
    return d, sum(x/y for x,y in zip(d,w))


def electrical(n, q, device_mohm, multiple, current=I, wire_mohm=.4):
    """Bilateral semiconductor banks plus copper, auxiliary and event costs."""
    _,w = balanced(n)
    _,weighted = fit(n,q)
    ohmic = RESERVE*current*weighted*(2*device_mohm+wire_mohm)*.001/multiple
    extra = (sum(q)/current*.50+.030)*n/120.
    return ohmic,extra,2*sum(w)*multiple


def material(n, q, r_mohm, die_mass, length, available, whg):
    """Relax contact conductances and copper cross sections to positive reals."""
    d,_ = fit(n,q)
    factor = RESERVE*I*sum(map(sqrt,d))**2
    a = factor*4*r_mohm*.001
    b = factor*COPPER*length**2
    D = (sqrt(a*die_mass)+sqrt(b))**2
    m_min = D/available
    opt = max(m_min,sqrt(D/whg))
    return a,b,m_min,opt,opt+(D/opt-available)/whg


def outputs():
    return {"coverage": searches(), "paths": topology(), "handoffs": handoffs()}


def read(filename):
    with (HERE/(filename+".csv")).open() as f:
        return list(csv.DictReader(f))


def check(name, rows, write):
    f = StringIO()
    wr = csv.writer(f,lineterminator="\n")
    for row in rows:
        wr.writerow(f"{x:.10f}" if isinstance(x,float) else x for x in row)
    path = HERE/(name+".csv")
    if write:
        path.write_text(f.getvalue())
    elif path.read_text() != f.getvalue():
        raise ValueError(name)
    print(name,len(f.getvalue().splitlines())-1)
