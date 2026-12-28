"""C85–86. Exact two-frequency constraints and out-of-band Re Z envelopes.

Use f/F as frequency coordinate and the signed imaginary impedance. Data
ingestion converts each shortest decimal representation into a rational.
The sharp upper endpoint is enclosed by constructive and dual certificates.
"""
from argparse import ArgumentParser
from collections import defaultdict
from csv import DictWriter
from dataclasses import dataclass
from fractions import Fraction as Q
from io import StringIO
from math import isfinite, log, sqrt
from pathlib import Path
from statistics import median

OUT = Path(__file__).resolve().parents[1]/"results"
TARGETS = (100000, 10000, 1000, 100, 10, 1)
BUDGETS = (Q(1,100), Q(1,10), Q(1))  # mOhm
PRECISION = Q(1,10**14)


def rational(x):
    return x if isinstance(x,Q) else Q(str(x))


@dataclass(frozen=True)
class Moments:
    u: Q
    v: Q
    q: Q
    p: Q
    l: Q
    k: Q

    @property
    def a(self):
        return self.u**2

    @property
    def b(self):
        return self.v**2

    @property
    def second(self):
        return self.k+self.a*self.p

    def feasible(self):
        q,p,l,k = self.q,self.p,self.l,self.k
        return (min(q,p,k) >= 0 and p**3 <= q*q*k and max(0,l)**2 <= p*k)

    def weight(self, cq, cp, cl, ck, cd):
        """l1 norm after combining shared terms, before taking absolute values."""
        h = self.b-self.a
        x = (cp-self.a*ck)/h
        y = (-cq/self.u+self.u*cl)/h
        z = cd/(1-self.b)
        return abs(x)+abs(y)+abs(ck-x+z)+abs((cq/self.v-self.v*cl)/h)+abs(z)

    def tolerance(self, forms, target=0):
        """Necessary per-channel absolute allowance for given linear tests."""
        d = (self.second-target)/(1-self.b)
        cost = Q(0)
        for cq,cp,cl,ck,cd in forms:
            residual = cq*self.q+cp*self.p+cl*self.l+ck*self.k+cd*d
            if residual < 0:
                cost = max(cost,-residual/self.weight(cq,cp,cl,ck,cd))
        return cost


def moments(f1,f2,F,real1,imag1,real2,imag2):
    """No target impedance enters any of these coordinates."""
    f1,f2,F,x,y,z,w = map(rational,(f1,f2,F,real1,imag1,real2,imag2))
    if not 0 < f1 < f2 < F:
        raise ValueError("need three increasing positive frequencies")
    u,v = f1/F,f2/F
    h = v*v-u*u
    p = (x-z)/h
    return Moments(u,v, (w/v-y/u)/h,p,(y*u-w*v)/h,z-u*u*p)


def tangent(x):
    """Linear majorant of h(z)=z/(1+z²), for 0<=x<=1."""
    if not 0 <= x <= 1:
        raise ValueError("tangent outside envelope")
    den = (1+x*x)**2
    return 2*x**3/den, (1-x*x)/den, Q(0), Q(0)


@dataclass(frozen=True)
class Certificate:
    kind: str
    primal: Q       # attainable E h
    coeff: tuple    # coefficients of J >= h, ascending
    v: Q            # attained normalized second moment
    S: Q = Q(0)     # roots of z² - S z + P
    P: Q = Q(0)

    def dual(self,m,l,k):
        c0,c1,c2,c3 = self.coeff
        return c0+c1*m+c2*l+c3*k


def polynomial(m,v,S,P,zero):
    """Touch h on the two positive roots and, if zero=True, also at zero."""
    if P < 1 or P*(P-1)>S*S:
        raise ArithmeticError("inadmissible majorant")
    D = S*S-(P-1)**2
    N = (P-1)**2+S*S
    j3 = D/N**2
    j2 = -2*S*(S*S-P*(P-1))/N**2
    j1 = ((S*S+2*P-1)*D-4*S*S*(P-1))/N**2
    j0 = 2*(P-1)*S*P*P/N**2
    if zero:
        if P!=1 or v*v-S*v*m+m*m>0 or S*m-v>1:
            raise ArithmeticError("invalid three-point distribution")
        primal = m-v/S
    else:
        if m*m-S*m+P >= 0 or m*S-P != v:
            raise ArithmeticError("positive atoms must straddle mean")
        primal = (S*P+(1-P)*m)/N
    return Certificate("with_zero" if zero else "two",primal,(j0,j1,j2,j3),v,S,P)


def maximum_h(m,l,k):
    """Maximize E h under mean m, second moment >= l, third <= k.

    The irrational branch returns a rational primal and majorant with a
    checked objective gap. All other endpoints are exact.
    """
    m,l,k = map(rational,(m,l,k))
    if m<=0 or k<m**3 or max(0,l)**2>m*k:
        raise ValueError("infeasible or zero mean")
    if m<=1 and l<=m*m:
        return Certificate("point",m/(1+m*m),tangent(m),m*m)
    if k==m**3:
        # Add (z-m)^2 (z+2m)/m to the tangent. |h''|<=3 globally.
        c1 = (1-m*m)/(1+m*m)**2
        j = (2*m**3/(1+m*m)**2+2*m*m,c1-3*m,Q(0),1/m)
        return Certificate("forced",m/(1+m*m),j,m*m)
    if l>m*m:
        S = (k-m*l)/(l-m*m)
        P = m*S-l
        if P<=1:
            return polynomial(m,l,(k+m)/l,Q(1),True)
        if P*(P-1)<=S*S:
            return polynomial(m,l,S,P,False)

    # Solve P(P-1)=S² for the optimal second moment v. The sign test
    # uses no division. Keep the feasible side with P>=1 and J2<=0.
    low = max(l,m*m)
    high = (m+k)/2  # >= sqrt(m k)
    for i in range(512):
        v = (low+high)/2
        p,s,d = m*k-v*v, k-m*v, v-m*m
        if p<d:
            high = v
        elif p*(p-d)>s*s:
            low = v
        else:
            high = v
            if i>=40:
                cert = polynomial(m,v,s/d,p/d,False)
                gap = cert.dual(m,l,k)-cert.primal
                if gap<0:
                    raise ArithmeticError("inverted bound")
                if gap<=PRECISION:
                    return cert
    raise ArithmeticError("insufficient rational bisection")


@dataclass(frozen=True)
class Prediction:
    lower: Q
    attainable: Q
    upper: Q
    pair_upper: Q
    order_upper: Q
    kind: str
    majorant: tuple


def predict(z):
    """Sharp Re Z(F) bracket conditional on two exact complex readings."""
    if not z.feasible():
        return None
    if z.p==0:
        return Prediction(*([z.second]*5),"constant",tangent(Q(0)))
    m,l,k = z.p/z.q,z.l/z.q,z.k/z.q
    cert = maximum_h(m,l,k)
    a,b = z.a,z.b
    lo = z.second-(1-b)*z.p*z.second/(z.second+(1-a)*z.p)
    def upper(h):
        return z.second-(1-b)*(z.p-(1-a)*z.q*h)
    j = tangent(min(m,Q(1)))
    pair = upper(j[0]+j[1]*m)
    order = z.second-(1-b)*a*z.p
    attainable = upper(cert.primal)
    hi = min(pair,upper(cert.dual(m,l,k)))
    if not 0<=lo<=attainable<=hi<=pair<=order:
        raise ArithmeticError("invalid nested estimates")
    return Prediction(lo,attainable,hi,pair,order,cert.kind,cert.coeff)


def tests(z, pred):
    """Return valid linear tests in q,p,l,k,d. Never use the held-out value."""
    q,p,l,k = z.q,z.p,z.l,z.k
    # A negative nominal p,q,k directly violates a moment constraint.
    inputs = [(1,0,0,0,0),(0,1,0,0,0),(0,0,0,1,0),
              (0,z.a,0,1,0),(0,z.b,0,1,0)]
    if p>0:
        u = p/q if q>0 else 1+max(k,0)/p
        inputs.append((2*u**3,-3*u*u,0,1,0))
    if l>0:
        u = l/p if p>0 else 1+max(k,0)/l
        inputs.append((0,u*u,-2*u,1,0))

    h = 1-z.a
    a2 = z.second
    t = h*p/(a2+h*p) if a2>0 and p>0 else Q(0)
    future = [(0,0,0,0,1), (0,1,0,0,-1),
              (0,(1-t)**2+z.a*t*t/h,0,t*t/h,-1)]
    u = max(Q(0),min(Q(1),p/q)) if q>0 else Q(1)
    majorants = [tangent(Q(0)),tangent(u),tangent(Q(1))]
    if pred is not None:
        majorants.append(pred.majorant)
    for j0,j1,j2,j3 in majorants:
        future.append((h*j0,h*j1-1,h*j2,h*j3,1))
    return inputs,future


def select(freq, F):
    """Nearest in log frequency. In a tie, choose the first (higher) frequency."""
    idx = []
    for center in (F/10,F/sqrt(10),F):
        i = min(range(len(freq)),key=lambda k: abs(log(freq[k]/center)))
        if max(freq[i]/center,center/freq[i])>1.15:
            return None
        idx.append(i)
    if not idx[0]>idx[1]>idx[2]:
        raise ValueError("overlapping or unsorted frequency selections")
    return idx


def lower_box(z, eps):
    """Monotone extension of the necessary lower bound over real input boxes."""
    x = z.second+(z.b-z.a)*z.p+eps
    y = max(0,z.second-eps)
    if x<y:
        raise ValueError("ordered inputs already excluded")
    if y==0:
        return Q(0)
    return x*y*(z.b-z.a)/((1-z.a)*x-(1-z.b)*y)


def evaluate(freq, re, im, F):
    ix = select(freq,F)
    if ix is None:
        return None
    return evaluate_at(freq,re,im,*ix)


def evaluate_at(freq,re,im,i,j,w):
    z = moments(freq[i],freq[j],freq[w],1000*rational(re[i]),1000*rational(im[i]),
                1000*rational(re[j]),1000*rational(im[j]))
    pred = predict(z)
    inputs,future = tests(z,pred)
    # Only now access the held-out real component. No target imaginary reading.
    actual = 1000*rational(re[w])
    prior = z.tolerance(inputs)
    post = z.tolerance(future,actual)
    if bool(prior) != (pred is None):
        raise ArithmeticError("eligibility and separating tests disagree")
    real_test = future[:4]
    budgets = {}
    harmonic = {Q(0): pred is not None and actual<pred.lower}
    for eps in BUDGETS:
        # Return labels at several absolute budgets. A sign failure or an
        # infeasible anchor pair is counted before any extrapolation test.
        harmonic[eps] = prior<=eps and actual+eps<lower_box(z,eps)
        if prior>eps:
            label = "input"
        elif actual+eps<0:
            label = "negative"
        elif z.tolerance(future[:2],actual)>eps:
            label = "slope"
        elif z.tolerance(real_test,actual)>eps or harmonic[eps]:
            label = "real"
        elif post>eps:
            label = "complex"
        else:
            label = "open"
        budgets[eps] = label
    res = dict(harmonic=harmonic,target_rise=(actual-z.second)/2,
               reversal=(z.a-z.b)*z.p/2,bad_q=z.q<0,budgets=budgets,f1=float(freq[i]),f2=float(freq[j]),F=float(freq[w]),
               input_error=prior,forecast_error=post,negative=max(0,-actual),target=actual,
               kind="incompatible",eligible=False)
    if pred is None:
        return res
    if bool(post) != (actual<pred.lower or actual>pred.upper):
        raise ArithmeticError("forecast and separating tests disagree")
    if pred.attainable < actual <= pred.upper:
        raise ArithmeticError("measured target in unresolved rounding interval")
    if actual<0:
        exact_label = "negative"
    elif z.tolerance(future[:2],actual)>0:
        exact_label = "slope"
    elif actual<pred.lower or actual>pred.order_upper:
        exact_label = "real"
    elif post:
        exact_label = "complex"
    else:
        exact_label = "open"
    return dict(res,kind=pred.kind,eligible=True,exact_label=exact_label,
                width=float(pred.upper-pred.lower),
                gap=float(pred.upper-pred.attainable),
                real_width=float(pred.order_upper-pred.lower),
                pair_width=float(pred.pair_upper-pred.lower),
                mono_width=float(z.second),too_low=actual<pred.lower,
                too_high=actual>pred.upper,real_only_fail=actual<pred.lower or actual>pred.order_upper,
                mono_fail=actual<0 or actual>z.second,
                miss=max(Q(0),pred.lower-actual,actual-pred.upper))


def verdict(r,eps):
    if eps:
        return r["budgets"][eps]
    if not r["eligible"]:
        return "input"
    return r["exact_label"]


def onset_rows(sweeps):
    """First exclusion on strictly positive readings, one count per sweep."""
    out = []
    for (model,cell), series in sorted(sweeps.items()):
        for eps in (Q(0),)+BUDGETS:
            first,real,complex_only,valid,harmonic = [],0,0,0,0
            for run in series:
                if not run or verdict(run[0],eps)=="input":
                    continue
                valid += 1
                found = []
                caught = False
                for row in run:
                    if row["target"]<=eps:
                        break
                    caught = caught or row["harmonic"][eps]
                    label = verdict(row,eps)
                    if label in ("slope","real","complex"):
                        found.append((row["F"],label))
                harmonic += caught
                if found:
                    first.append(found[0][0])
                    real += any(label!="complex" for _,label in found)
                    complex_only += all(label=="complex" for _,label in found)
            out.append(dict(model=model,serial=cell,error_mOhm=float(eps),sweeps=len(series),
                            input_not_excluded=valid,positive_fail=len(first),
                            real_alone=real,harmonic=harmonic,complex_only=complex_only,
                            first_min_Hz=min(first,default=""),first_median_Hz=median(first) if first else "",
                            first_max_Hz=max(first,default="")))
    return out


def transition_rows(sweeps):
    """Retrospective scan with the two primary anchors held fixed."""
    out = []
    for (model,cell), series in sorted(sweeps.items()):
        for eps in (Q(0),Q(1,10)):
            for ordinal in range(max(map(len,series), default=0)):
                rows = [s[ordinal] for s in series if ordinal<len(s)]
                kinds = [verdict(r,eps) for r in rows]
                before = sum(all(x["target"]>eps for x in s[:ordinal+1])
                             and verdict(s[ordinal],eps) not in ("input","open")
                             for s in series if ordinal<len(s))
                out.append(dict(model=model,serial=cell,error_mOhm=float(eps),number=ordinal+1,
                                f_min_Hz=min(r["F"] for r in rows),f_max_Hz=max(r["F"] for r in rows),
                                sweeps=len(rows),fail_through_positive=before,
                                **{k:kinds.count(k) for k in ("input","negative","slope","real","complex","open")}))
    return out


def summarize(records):
    groups = defaultdict(list)
    scans = defaultdict(list)
    seen = set()
    for model,cell,T,s,f,re,im in records:
        if model=="CY" and T<=0:
            model = "CY_extra"
        k = (model,cell,T,s)
        if k in seen:
            raise ValueError("duplicate sweep")
        seen.add(k)
        if not all(isfinite(v) and v>0 for v in f):
            raise ValueError("invalid frequency")
        for F in TARGETS:
            row = evaluate(f,re,im,F)
            groups[model,F,"all"].append(row)
            if F==TARGETS[0]:
                groups[model,F,cell].append(row)
                if row is not None:
                    i,j,_ = select(f,F)
                    run = [evaluate_at(f,re,im,i,j,k) for k in range(j-1,-1,-1)]
                    for key in ("all",cell):
                        scans[model,key].append(run)
    exact,robust = [],[]
    for (model,F,cell),rows in sorted(groups.items()):
        valid = [r for r in rows if r is not None]
        yes = [r for r in valid if r["eligible"]]
        key = dict(model=model,target_Hz=F,serial=cell,sweeps=len(rows),skipped=len(rows)-len(valid))
        row = dict(key,input_fail=len(valid)-len(yes),eligible=len(yes),
                   real_reversal=sum(r["reversal"]>0 for r in valid),negative_q=sum(r["bad_q"] for r in valid),
                   negative_targets=sum(r["negative"]>0 for r in valid),
                   misses_negative=sum(r["negative"]>0 for r in yes))
        for name in ("f1","f2","F"):
            for label,fn in (("min",min),("max",max)):
                row[name+"_"+label+"_Hz"] = fn((r[name] for r in valid),default="")
        for name in ("mono_fail","real_only_fail","too_low","too_high"):
            row[name] = sum(r[name] for r in yes)
        for name in ("mono_width","real_width","pair_width","width"):
            row["median_"+name+"_mOhm"] = median(r[name] for r in yes) if yes else ""
        row["max_miss_mOhm"] = max((float(r["miss"]) for r in yes),default="")
        row["max_gap_mOhm"] = max((r["gap"] for r in yes),default="")
        for kind in ("constant","point","forced","two","with_zero"):
            row[kind] = sum(r["kind"]==kind for r in yes)
        exact.append(row)
        for eps in BUDGETS:
            survivors = [r for r in valid if r["input_error"]<=eps]
            failures = [r for r in survivors if r["budgets"][eps]!="open"]
            robust.append(dict(key,error_mOhm=float(eps),input_excluded=len(valid)-len(survivors),
                input_real_reversal=sum(r["reversal"]>eps for r in valid),
                further_excluded=len(failures),of_those_real_rise=sum(r["target_rise"]>eps for r in failures),
                of_those_negative=sum(r["negative"]>eps for r in failures),
                inconclusive=len(survivors)-len(failures),
                total_excluded=len(valid)-len(survivors)+len(failures),
                among_exact_inputs=sum(r["eligible"] for r in failures)))
    return {"exact":exact,"robust":robust,"transition":transition_rows(scans),
            "onset":onset_rows(scans)}


def replay(root,write=False):
    from rehm_impedance import spectra
    for label, rows in summarize(spectra(root)).items():
        out = StringIO()
        writer = DictWriter(out,fieldnames=list(rows[0]),lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({k:format(v,".9g") if isinstance(v,float) else v for k,v in row.items()})
        name = OUT/("impedance_extrapolation_"+label+".csv")
        if write:
            name.write_text(out.getvalue())
        elif name.read_text()!=out.getvalue():
            raise ValueError("stale results "+name.name)
        print(name.name,len(rows),"rows")


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("--root",type=Path,required=True)
    p.add_argument("--write",action="store_true")
    args = p.parse_args()
    replay(args.root,args.write)
