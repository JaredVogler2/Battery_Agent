"""Extract aggregate electrical tests. No raw source curves copied."""
from pathlib import Path
from hashlib import sha256
from html import unescape
import re, json
from argparse import ArgumentParser
import sys
from itertools import pairwise
from math import fsum
from routing import HERE, STATES, RESERVE, thresholds, check

sys.path.insert(0,str(HERE.parent/"extension"))
from source import SONG, FILES, profiles
from voltage_profile import terminal, segments, series_mean

PARTS = [
    ("ipt2.pdf","2f4a45447ae543c9202acbf012dd3859d784d8ae64348617bdc63eeadc142e3c"),
    ("ad.pdf","2fc8d931da744f5d279e15e2dc8fb7e80feba17e22460c0210fdd29350b04815"),
]


def package(cache):
    """Match the manufacturer part ID explicitly on a related-device page."""
    page = unescape((cache/"IPT012N08N5.html").read_text())
    for hit in re.finditer(r'"packageDetails"\s*:\s*{',page):
        names = re.findall(r'"opnName"\s*:\s*"([^"]+)"',page[:hit.start()])
        if names and names[-1] == "IPT015N10N5ATMA1":
            data = json.JSONDecoder().raw_decode(page[hit.end()-1:])[0]
            fields = ("packageName","weight","weightUOM","bodyLength","bodyWidth","bodySizeUOM")
            return tuple(data[k] for k in fields)
    raise ValueError("Manufacturer page changed. Check package mass.")


def device(cache):
    import fitz
    if package(cache)!=("PG-HSOF-8-1",774.,"mg",10.375,9.9,"mm"):
        raise ValueError("Review package dimensions and mass")
    for name,digest in PARTS:
        if sha256((cache/name).read_bytes()).hexdigest()!=digest:
            raise ValueError(name)
    with fitz.open(cache/"ad.pdf") as d:
        if "225" not in d[2].get_text() or "LTC7001" not in d[0].get_text():
            raise ValueError("driver")
    with fitz.open(cache/"ipt2.pdf") as d:
        curves = d[7].get_drawings()
        yield ("Tj_C","typical_digitized_mohm","max_digitized_mohm","rounded_case_mohm")
        for t,scenario in ((25,1.5),(60,1.8),(100,2.2),(125,2.5),(150,2.8)):
            values = []
            for offset in (7,53):
                xy = curves[offset+(t+55)//5]["items"][0][1]
                if abs(xy.x-(85.372+.90024*(t+55)))>.02:
                    raise ValueError("graph axis mismatch")
                values.append(round((364-xy.y)/68.8,3))
            if abs(values[1]-scenario)>.035:
                raise ValueError("Review rounded cases")
            yield t,*values,scenario


def cells(cache):
    if sha256((cache/SONG).read_bytes()).hexdigest()!=FILES[SONG][1]:
        raise ValueError("unexpected Song workbook")
    gen = profiles(cache)
    out = {}
    try:
        for n in (5,50,150,400):
            study,k,arm,unit,_,curve,_ = next(gen)
            if (study,k,arm,unit)!=("Song40",n,"4320","Wh"):
                raise ValueError("Song curve order")
            if not all(2. <= v <= 4.3 for _,v in curve):
                raise ValueError("Cell outside voltage range")
            out[n] = curve
    finally:
        gen.close()
    return out


def guards(p):
    """Wh lying outside nominal 48–70 V bypass for each fixed series count."""
    for s in range(12,36):
        t,h = [],[]
        for x,a,b in segments(p,[48/s,70/s]):
            mid = (a+b)/2
            if s*mid < 48:
                t.append(x*mid)
            elif s*mid > 70:
                h.append(x*mid)
        yield s,fsum(t),fsum(h)


def split(p,z):
    """Classify all increments. Require one traversal without any switch chatter."""
    cuts = thresholds(z)
    state = 0
    out = [0.]*len(z)
    for x,a,b in segments(p,cuts):
        now = sum(1 for v in cuts if .5*(a+b)<v)
        if now not in (state,state+1):
            raise ValueError("A rebound would need a stateful model")
        out[now] += x
        state = now
    if not (state==len(z)-1 and abs(sum(out)-p[-1][0])<1e-7):
        raise ValueError("Unexpected transitions")
    return out


def aggregate(curves):
    yield ("cycle","N","cell_Wh","cell_Ah","tail16_Wh","best_s",
           "best_below_Wh","best_above_Wh","stage1_Ah","stage2_Ah","stage3_Ah","stage4_Ah")
    for cycle,p in curves.items():
        values = list(guards(p))
        s,t,h = min(values,key=lambda r: r[1]+r[2])
        for n,z in STATES.items():
            yield (cycle,n,terminal(p),p[-1][0],values[4][1],s,t,h,*split(p,z))


def exhaustion(p,eta,n=240,independent=False):
    """Threshold independent of the early-cutoff cell's entire voltage curve.

    The weak cell stops at q. It stays in [2,4.3] until then. Integrate
    backwards, adding healthy energy recovered by the other strings while
    deducting lost opportunity for the reference to incur a tail loss.
    """
    parts = list(segments(p,(3.,(48-2)/15,(48-4.3)/15)))
    def cap(a,b):
        v = .5*(a+b)
        if independent:
            return min(48.,15*v+4.3) if 15*v+2<48 else 0.
        return 15*v+4.3
    r = 1-eta
    t = fsum(d*(a+b)/2 for d,a,b in parts if a+b<6)
    weak_full = fsum(d*cap(a,b) for d,a,b in parts)
    want = r*((n-16)*t+weak_full)
    deficit = 0.
    for dq,a,b in reversed(parts):
        def worth(x):
            c = b+(a-b)*x/dq
            return x*((n-16)*(b+c)/2+r*cap(b,c))
        if worth(dq) >= want:
            lo,hi = 0.,dq
            for _ in range(60):
                mid = (lo+hi)/2
                if worth(mid)<want:
                    lo = mid
                else:
                    hi = mid
            return deficit+hi
        want -= worth(dq)
        deficit += dq
    raise ValueError("Never catches up")


def mismatch(curves):
    yield ("healthy_cycle","efficiency","N","healthy_Ah","universal_lead_Ah",
           "lead_pct","separate_loads_Ah","real_400_difference_Ah",
           "peer_gain_lower_Wh","peer_gain_Wh","separate_loads_gain_Wh",
           "forced15_Ah","forced15_min_gap_mV","forced15_max_gap_mV",
           "necessary_pair_resistance_mohm_1pct","parity_loss_120_Wh")
    for k,p in curves.items():
        for eta in (.98,.99):
            lead = exhaustion(p,eta)
            line = (k,eta,240,p[-1][0],lead,100*lead/p[-1][0],exhaustion(p,eta,independent=True))
            if k==400:
                yield (*line, *([""]*9))
                continue
            p = series_mean([(1,p)])
            old = series_mean([(1,curves[400])])
            # Interpolate on common Ah until the first exhausted cell.
            mixed = series_mean([(1,p),(1,old)])
            branch = series_mean([(15,p),(1,old)])
            extra = series_mean([(2,p),(1,old)])
            weak = old[-1][0]
            full = list(guards(p))[4][1]
            loss = list(guards(branch))[4][1]
            healthy = series_mean([(1,p),(0,old)])
            remainder = terminal(p)-terminal(healthy)
            upper = 15*terminal(healthy)+4.3*weak
            def gain(x):
                return RESERVE*(224*remainder-(1-eta)*(224*full+x))
            # 120 cells in an equal split. Mean V in this open interval
            # forces 15 in the 1 V nominal reserve model.
            forced, loss15, deltas = 0.,0.,[]
            for j,((a,u),(b,v)) in enumerate(pairwise(mixed)):
                du, dv = 6*(extra[j][1]-u),6*(extra[j+1][1]-v)
                points = {0.,1.}
                for c in (69/20,49/12):
                    if min(u,v)<c<max(u,v):
                        points.add((c-u)/(v-u))
                if du*dv<0:
                    points.add(du/(du-dv))
                for l,h in pairwise(sorted(points)):
                    if 69/20<u+(v-u)*(l+h)/2<49/12:
                        x,y = du+(dv-du)*l,du+(dv-du)*h
                        forced += (b-a)*(h-l)
                        loss15 += 4*(b-a)*(h-l)*(abs(x)+abs(y))/2
                        deltas.extend([x,y])
            low,high = min(deltas),max(deltas)
            yield (*line,p[-1][0]-weak,gain(upper),gain(16*terminal(branch)),
                   gain(16*loss),forced,
                   low*1000,high*1000,1000*(high-low)/(.02*11.7),loss15)


def availability(curves):
    yield "cycle","N","eligible_s","Ah"
    for k,p in curves.items():
        for n,z in STATES.items():
            by_group = {}
            for x,a,b in segments(p,[v/s for s in z for v in (49.,69.)]):
                group = " ".join(str(s) for s in z if 49<=s*(a+b)/2<=69.)
                if not group:
                    raise ValueError("No admissible state")
                by_group[group] = by_group.get(group,0.)+x
            for group,x in by_group.items():
                yield k,n,group,x


def replay(cache,write=False):
    c = cells(cache)
    check("inputs",aggregate(c),write)
    check("availability",availability(c),write)
    check("mismatch",mismatch(c),write)


if __name__=="__main__":
    ap = ArgumentParser(description=__doc__)
    ap.add_argument("cache",type=Path)
    ap.add_argument("--parts",type=Path)
    ap.add_argument("--write",action="store_true")
    args = ap.parse_args()
    replay(args.cache,args.write)
    if args.parts:
        check("device",device(args.parts),args.write)
