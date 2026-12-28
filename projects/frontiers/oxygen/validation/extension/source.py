"""Compute scalar electrical measurements directly from hash-checked public source workbooks."""
import argparse
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile

from voltage_profile import reduce_profile, split_cycle, rht_common, terminal, series_mean

PMC = "https://pmc-oa-opendata.s3.amazonaws.com"
SONG = "41467_2026_76366_MOESM3_ESM.xlsx"
ZHENG = "41467_2026_72531_MOESM4_ESM.zip"
FILES = {
    SONG: ("PMC13534720.1", "794eaa3c5caebd190f1993deb4d4f2de9497aebb9f975e7bc7f013e87cfaf2d5"),
    ZHENG: ("PMC13385767.1", "ea0551739f44171b5c89dd02ddd2db55712d0124daf286a195854eee2c291f77"),
}


def sources(cache, fetch=False):
    for name, (pmc, digest) in FILES.items():
        p = cache / name
        if fetch and not p.exists():
            cache.mkdir(parents=True, exist_ok=True)
            with urlopen(f"{PMC}/{pmc}/{name}", timeout=90) as f:
                data = f.read()
            if sha256(data).hexdigest() != digest:
                raise ValueError(f"unknown version of {name}")
            p.write_bytes(data)
        if sha256(p.read_bytes()).hexdigest() != digest:
            raise ValueError(f"SHA mismatch for {name}")


def xy(rows, start, col):
    return [(float(a), float(b)) for r in rows[start:] for a, b in [r[col:col + 2]]
            if isinstance(a, (int, float)) and isinstance(b, (int, float))]


def profiles(cache):
    from openpyxl import load_workbook
    song = load_workbook(cache / SONG, read_only=True, data_only=True)
    try:
        large = list(song["Supplementary Fig. 33"].values)
        for offset, mode, energy_col in ((9, "4320", 5), (22, "4330", 0)):
            for j, n in enumerate((5, 50, 150, 400)):
                points = xy(large, 3, offset + 3 * j)
                ch, dis = split_cycle(points)
                age, specific = large[n + 2][energy_col:energy_col+2]
                if age != n or dis[-1][1] != (2. if mode == "4320" else 3.):
                    raise ValueError("unexpected S33 column or voltage")
                yield "Song40", n, mode, "Wh", ch, dis, specific
        small = list(song["Figure 4"].values)
        for offset, mode in ((47, "4320"), (29, "4330")):
            for j, n in enumerate((1, 50, 150)):
                ch = xy(small, 3, offset + 6 * j)
                dis = xy(small, 3, offset + 6 * j + 3)
                yield "Song1p5", n, mode, "Wh/kg", ch, dis, None
        middle = list(song["Supplementary Fig. 12"].values)
        for n, rows, deep, shallow in ((50, middle, 16, 22), (150, small, 87, 81)):
            for col, mode in ((deep, "4320"), (shallow, "4330")):
                dis = rht_common(xy(rows, 3, col))
                yield "SongRHT", n, mode, "Wh/kg", [], dis, None
    finally:
        song.close()
    with ZipFile(cache / ZHENG) as z:
        zheng = load_workbook(BytesIO(z.read("Source Date/Figure 4.xlsx")), read_only=True, data_only=True)
    try:
        for name, mode in (("Figure 4f", "Si-C"), ("Figure 4g", "graphite")):
            ch, dis = split_cycle(xy(list(zheng[name].values), 2, 0))
            yield "Zheng14", 1, mode, "Wh", ch, dis, None
    finally:
        zheng.close()


def pack_stress(traces):
    """Heterogeneous combinations are a synthetic pressure test, not measured strings."""
    for young, old in [(5, 400), (50, 400), (150, 400)]:
        for mode in ("4320", "4330"):
            a, b = traces[mode, young], traces[mode, old]
            if a[-1][0] <= b[-1][0]:
                raise ValueError("unexpected pairing")
            mean = series_mean([(15, a), (1, b)])
            m = reduce_profile(mean)
            available = (15 * terminal(a) + terminal(b)) / 16
            yield dict(protocol=mode, young=young, old=old, stop_Ah=mean[-1][0],
                       pack_stop_V=16 * mean[-1][1], younger_stop_V=(16 * mean[-1][1] - b[-1][1]) / 15,
                       remaining_per_younger_Ah=a[-1][0] - b[-1][0],
                       energy_if_independent_Wh=16 * available, pack_Wh=16 * terminal(mean),
                       pack_above48_Wh=16 * m["high"], unserved_pct=100 * (1 - terminal(mean) / available),
                       pack_usable_Wh=16 * .98 * (terminal(mean) - .15 * m["stage_in"]))


def throughput(cache):
    """Cumulative positive-mass-specific energy. Never extrapolate sparse voltage traces."""
    from openpyxl import load_workbook
    song = load_workbook(cache / SONG, read_only=True, data_only=True)
    try:
        s33 = list(song["Supplementary Fig. 33"].values)
        fig7 = list(song["Figure 7"].values)
    finally:
        song.close()

    def energies(sheet, col, count):
        pts = xy(sheet, 3, col)
        if [n for n, _ in pts] != list(range(1, count + 1)):
            raise ValueError("unexpected cycle index")
        return [whkg / 1000 for _, whkg in pts]

    control = energies(s33, 0, 400)
    for mode, raw in [("4320", energies(s33, 5, 400)), ("425200", energies(fig7, 21, 883))]:
        for n in sorted(set([50, 150, 400, len(raw)])):
            ref = sum(control[:n]) if n <= len(control) else None
            yield dict(protocol=mode, cycles=n, positive_kWh_per_kg=sum(raw[:n]),
                       shallow_kWh_per_kg=ref if ref else "")


def summaries(cache, fetch=False):
    sources(cache, fetch)
    traces = {}
    rows = []
    for study, n, mode, unit, ch, dis, specific in profiles(cache):
        if study == "Song40":
            traces[mode, n] = dis
        for bus, floor in [(3., 0.), (3., 2.5), (3.1, 0.)]:
            if (mode == "4330" or study == "SongRHT") and (bus, floor) != (3., 0.):
                continue
            r = reduce_profile(dis, bus, floor)
            rows.append(dict(study=study, cycle=n, protocol=mode, unit=unit, bus_V=bus, discard_below_V=floor,
                       discharge_n=len(dis), first_bin=dis[0][0] * dis[0][1],
                       charge=terminal(ch) if ch else "", discharge=terminal(dis),
                       end_capacity=dis[-1][0], vmin=min(v for _, v in dis),
                       implied_mass_g=1000 * terminal(dis) / specific if specific else "", **r))
    return {"measurements.csv": rows, "series.csv": list(pack_stress(traces)),
            "throughput.csv": list(throughput(cache))}


if __name__ == "__main__":
    from extension import check
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("cache", type=Path)
    cli.add_argument("--fetch", action="store_true", help="download missing source files outside the repo")
    cli.add_argument("--write", action="store_true", help="replace the summary table")
    args = cli.parse_args()
    for key, values in summaries(args.cache, args.fetch).items():
        check(key, values, args.write)
