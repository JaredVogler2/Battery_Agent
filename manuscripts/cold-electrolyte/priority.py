"""Independently check overlap with Fischer et al., Zenodo 20748573.

Run with NumPy and a path to the F21 folder. Optional --source points to
the v0.1.2 source ZIP. Never execute external notebooks or pickle files.
"""
import argparse
import base64
from collections import defaultdict, Counter
import csv
from hashlib import sha256
from itertools import combinations, permutations
import json
from math import log10
from pathlib import Path
from zipfile import ZipFile

import numpy as np

SOURCE = "5c0fbca63edfcf4b50aba498daf0029297d429179d60b4437288236e62516166"
PLOT = "757c984acdec2ea213390bd51edaa6d14c7422ce5b84b7562535c9456aa5d91c"
# ID, four feature coordinates rounded as printed, F21 identifier
PANELS = [(57, (.017,.108,.542,0), "Y131"), (62, (.077,.102,.734,0), "Y052"),
          (163, (.074,1,.735,0), "Y055"), (180, (.094,1,0,.304), "Y044")]
PAIRS = [('Y055','Y061'), ('Y054','Y060'), ('Y053','Y058'),
         ('Y052','Y057'), ('Y051','Y056')]


def rawdata(root):
    k = ("LiPF6_mmol", "LiFSI_mmol", "EC_mmol", "EMC_mmol", "PC_mmol")
    data = defaultdict(lambda: defaultdict(list))
    labels = {}
    with (root / "data/curves.csv").open() as stream:
        for row in csv.DictReader(stream):
            if not row["trace"].startswith("Y"):
                continue
            key = tuple(float(row[name]) for name in k)
            labels[key] = row["recipe"]
            for col, value in row.items():
                if col.startswith("k") and value:
                    data[key][int(col[1:])].append(float(value)/1000)
    # The reduced notebook sorts in reported component mmol columns,
    # then inverse temperature. IDs run from 1 in this order.
    return {n: (labels[key], coords(key), data[key])
            for n, key in enumerate(sorted(data), 1)}


def coords(key):
    p, f, e, m, c = key
    return ((p+f)/(p+f+e+m+c), p/(p+f), e/(e+m), c/(e+m+c))


def check_ids(records):
    if len(records) != 211:
        raise ValueError("Unexpected composition count")
    for n, shown, recipe in PANELS:
        full = records[n][1]
        by_rounding = [i for i, (_, x, _) in records.items()
                       if tuple(round(v, 3) for v in x) == shown]
        by_sum = [i for i, (_, x, _) in records.items()
                  if np.isclose(sum(x), sum(full))]
        if by_rounding != [n] or by_sum != [n] or records[n][0] != recipe:
            raise ValueError(f"Ambiguous notebook panel {n}")
        print(f"S5 ID {n} = {recipe}. Unique by rounded labels and plotted feature sum.")


def design(order):
    # Quadratic in reduced inverse temperature. A shift of
    # the regression pivot preserves predictions including the interim filter.
    arr = np.array([1000/(273.15+t)-1000/333.15 for t in order])
    return np.column_stack([np.ones_like(arr), -arr, -arr**2])


def fit(records, table, draws):
    """LECA-style one-draw-per-temperature models in feature order."""
    rng = np.random.default_rng(42)
    res = {}
    for ident in sorted(records, key=lambda n: records[n][1]):
        ts = table[ident]
        temps = [t for t in ts if ts[t]]
        X = design(temps)
        if len(temps) < 4:
            raise ValueError("Insufficient sampling")
        # NumPy's single nonreplacement choice is an integer draw. Check
        # equivalence below against archived D2 and D3 aggregate figures.
        logs = [np.log10(ts[t]) for t in temps]
        ix = rng.integers([len(q) for q in logs], size=(draws,len(temps)))
        ys = np.stack([v[ix[:,j]] for j,v in enumerate(logs)])
        co = np.linalg.lstsq(X, ys, rcond=None)[0]
        mae = np.log(np.mean(np.abs(X@co - ys)))
        res[ident] = (np.mean(co,axis=1), np.std(co,axis=1,ddof=1), mae)
    return res


def predict(fitrow, t):
    d = 1000/(273.15+t)-1000/333.15
    a, b, c = fitrow[0]
    return a-b*d-c*d*d  # log10(S/cm)


def build(records):
    first, reduced, peer = {}, {}, {}
    raw, draws, bad, cold, lone = 0, 0, 0, 0, 0
    for n, (_, _, groups) in records.items():
        first[n] = {t:[v for v in values if v>0] for t,values in groups.items()}
        reduced[n], peer[n] = {}, {}
        for t in sorted(groups,reverse=True):
            values = groups[t]
            raw += len(values)
            # As in g.sample(..., random_state=42), reset seed in EVERY group.
            ii = np.random.RandomState(42).choice(len(values),size=min(3,len(values)),replace=False)
            pos = [values[i] for i in ii if values[i] > 0]
            draws += len(ii)
            bad += len(ii)-len(pos)
            if t == -30:
                cold += len(pos)
                continue
            reduced[n][t] = pos
            # The 0.1 threshold acts in base-10 log conductivity.
            keep = [v for i,v in enumerate(pos)
                    if len(pos)==1 or any(i!=j and abs(log10(v/w))<=.1
                                          for j,w in enumerate(pos))]
            lone += len(pos)-len(keep)
            peer[n][t] = keep
    if (raw, draws, bad, cold, lone) != (10938,6220,22,596,47):
        raise ValueError((raw,draws,bad,cold,lone))
    # Notebook 1.2 cell 15 fits the original subsample before peer exclusions.
    if len({(x[0],x[2],x[3]) for _, x, _ in records.values()}) != 211:
        raise ValueError("Cannot recover the intermediate-fit key uniquely")
    mid = fit(records, reduced, 50)
    rejected, final = [], {}
    for n, ts in peer.items():
        final[n] = {}
        for t, vals in ts.items():
            final[n][t] = []
            for v in vals:
                if abs(log10(v)-predict(mid[n], t)) < .15:
                    final[n][t].append(v)
                else:
                    rejected.append((n,t,round(v,6)))
    # v0.1.2 notebook 1.2, cell 17, displayed table (S/cm to 6 decimals).
    reference = [(132,-20,.002294),(132,-20,.002211),(151,-10,.001455),
                 (151,-20,.000760),(207,-20,.000029),(207,-20,.000029),
                 (210,-10,.000047),(210,-10,.000047),(210,-10,.000048),
                 (210,-20,.000073)]
    if rejected != reference:
        raise ValueError("Arrhenius disagreement exclusions differ from the notebook")
    print("Matched all 10 residual-screen exclusions")
    return first,reduced,final


def check_figures(root,records,tables):
    fs = [fit(records, tables[i], n) for i,n in enumerate((200,200,50))]
    paper = list(csv.DictReader((root/'data/published_fits.csv').open()))
    sequence = list(fs[0])
    excluded = [[j for j,n in enumerate(sequence) if f[n][2]>-2.5] for f in fs]
    if excluded != [[194], [194], []]:
        raise ValueError("Incompatible row alignment")
    keep = [n for j,n in enumerate(sequence) if j!=194]
    arr = np.array([[f[n][0] for n in keep] for f in fs])
    arr[:,:,0] -= np.log10([records[n][1][0] for n in keep])
    old = np.array([[float(r[k]) for k in ('S0','S1','S2')] for r in paper])
    np.testing.assert_allclose(old, arr[0], atol=1e-10, rtol=0)
    var = np.array([[f[n][1]**2 for n in keep] for f in fs]).mean(axis=1)
    # Cell 6, mean squared coefficient uncertainties in D1, D2 and D3.
    np.testing.assert_allclose(var, np.array([[155,9769,15572],[125,8096,15443],
                                            [40,1407,1653]])/1e6, atol=5e-7, rtol=0)
    compare = [(arr[a]-arr[b])**2 for a,b in combinations(range(3),2)]
    # Cell 7, D1-D2, D1-D3 and D2-D3. The last source label has a typo.
    np.testing.assert_allclose(np.max(compare,axis=1),
        [[.001399,.074845,.265425],[.004527,.312356,.705122],[.004093,.367238,.831784]],
        atol=5e-7,rtol=0)
    np.testing.assert_allclose(np.mean(compare,axis=1),
        [[.000046,.003598,.007606],[.000100,.006013,.014511],[.000056,.002886,.007705]],
        atol=5e-7,rtol=0)
    # Cell 10, the three fitted coefficients in each panel, to three decimals.
    panel_values = {
        57:[[-.419,.282,.532],[-.431,.290,.466],[-.421,.429,.217]],
        62:[[-.672,.561,.604],[-.696,.291,1.100],[-.696,.302,1.088]],
        163:[[-.676,.420,.830],[-.666,.448,.850],[-.667,.375,1.080]],
        180:[[-.902,.430,.261],[-.892,.449,.236],[-.890,.453,.233]]}
    for n, values in panel_values.items():
        np.testing.assert_allclose(arr[:,keep.index(n),:],values,atol=5e-4,rtol=0)
    print("Matched D1 archived curves, 27 summary numbers and 36 plotted coefficients")
    return fs


def summary(records,tables,fs):
    names = {records[n][0]:n for n in records}
    fields = ("recipe","id","scheme","lowest_fit_T_C","n_minus20","low_minus20",
              "predicted_minus20_mS_cm","log_mae")
    rows=[]
    for a,b in PAIRS:
        for name in [a,b]:
            n = names[name]
            for i,(t,f) in enumerate(zip(tables,fs),1):
                low_T = min(temp for temp in t[n] if t[n][temp])
                vals = t[n][-20]
                rows.append((name,n,f"D{i}",low_T,len(vals),sum(v<.00125 for v in vals),
                             f"{1000*10**predict(f[n],-20):.6f}",f"{f[n][2]:.6f}"))
    return fields, rows


def sensitivity(records,tables):
    """Vary only the paired six-read recipes and keep the 50-fit RNG seed.

    As in the notebook, reuse the same ordered three indices in every
    temperature group of equal size. This enumerates a paired perturbation,
    not laboratory replicates or a rerun of 120 global sampling seeds.
    """
    ns = (132,133)
    rows = []
    for ix in permutations(range(6),3):
        src = tables[1].copy()
        final = tables[2].copy()
        for n in ns:
            src[n] = {t:[records[n][2][t][j] for j in ix] for t in src[n]}
        mid = fit(records,src,50)
        for n in ns:
            final[n] = {}
            for t,vals in src[n].items():
                final[n][t] = [v for i,v in enumerate(vals)
                               if any(i!=j and abs(log10(v/w))<=.1 for j,w in enumerate(vals))
                               and abs(log10(v)-predict(mid[n],t))<.15]
        out = fit(records,final,50)
        if any(out[n][2]>-2.5 for n in ns):
            raise ValueError("Fit excluded by the last cutoff")
        v0,v1 = [float(1000*10**predict(out[n],-20)) for n in ns]
        count = sum(v>=.00125 for v in src[132][-20])
        if (v0>v1)!=(count>=2):
            raise ValueError("Sensitivity result changed")
        rows.append((*ix,count,len(final[132][-20]),len(final[133][-20]),
                     f"{v0:.6f}",f"{v1:.6f}",int(v0>v1)))
    check = Counter((bool(r[4]),r[-1]) for r in rows)
    if check != {(False,0):24,(False,1):23,(True,0):36,(True,1):37}:
        raise ValueError("Unexpected subset sensitivity")
    print("120 paired ordered selections verified, 60 favor each fitted curve")
    return ("i0","i1","i2","Y053_high_selected","Y053_kept","Y058_kept",
            "Y053_fit_mS_cm","Y058_fit_mS_cm","Y053_higher"),rows


def verify_csv(output, name, table, write):
    path = output / name
    fields, rows = table
    if write:
        with path.open("w", newline="") as f:
            csv.writer(f,lineterminator="\n").writerows([fields,*rows])
    with path.open(newline="") as f:
        if list(csv.reader(f)) != [list(map(str,r)) for r in (fields,*rows)]:
            raise ValueError(f"Stale table {path}")


def source_check(path):
    if sha256(path.read_bytes()).hexdigest() != SOURCE:
        raise ValueError("Unexpected Zenodo source file")
    with ZipFile(path) as archive:
        selected = next(k for k in archive.namelist() if k.endswith('/1.3_compare_preprocessing_schemes_Li.ipynb'))
        doc = json.loads(archive.read(selected))
    data = doc['cells'][10]['outputs'][0]['data']['image/png']
    if sha256(base64.b64decode(data)).hexdigest()!=PLOT:
        raise ValueError("Unexpected plot")
    print("Notebook and stored figure hashes confirmed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="F21 folder containing data/curves.csv")
    parser.add_argument("--source", type=Path, help="optional Fischer v0.1.2 ZIP")
    parser.add_argument("--out", type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument("--write", action="store_true", help="replace the two local CSVs")
    args = parser.parse_args()
    if args.source is not None:
        source_check(args.source)
    raw = rawdata(args.folder)
    check_ids(raw)
    tables = build(raw)
    models = check_figures(args.folder,raw,tables)
    verify_csv(args.out,"schemes.csv",summary(raw,tables,models),args.write)
    verify_csv(args.out,"triples.csv",sensitivity(raw,tables),args.write)
